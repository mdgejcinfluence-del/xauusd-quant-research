#!/usr/bin/env python3
"""MA-062 Axe E: valeur informationnelle comparee (memes candidats,
meme split, memes labels que MA-059/061):
1 XAU seul; 2 XAU+volatilite; 3 XAU+macro (proximite FOMC);
4 XAU+intermarche+volatilite; 5 combinaison complete.
Features intermarche point-in-time: retours USDJPY/XAGUSD
15/60 min et divergence XAU contre USDJPY (signe attendu inverse)."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
O = pathlib.Path('docs/checkpoints/MA_062')
TMP = pathlib.Path('/tmp/ma062')
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T = T[~T.ambigu].dropna(subset=['vol_15m']).reset_index(drop=True)
for instrument, prefixe in [('USDJPY', 'jpy'), ('XAGUSD', 'xag')]:
    M = pd.read_parquet(TMP / f'{instrument}_m1.parquet'); mid = M.mid
    F = pd.DataFrame({'ret15': mid - mid.shift(15), 'ret60': mid - mid.shift(60)})
    pos = np.searchsorted(M.index.astype('datetime64[ns]').astype('int64').to_numpy(), T.ts_candidate.astype('datetime64[ns]').astype('int64').to_numpy())
    V = F.iloc[np.clip(pos, 0, len(F) - 1)].reset_index(drop=True)
    T[f'{prefixe}_ret15'] = V.ret15.values / (mid.std() if False else 1) * np.nan_to_num(1)  # echelle brute documentee
    T[f'{prefixe}_ret15'] = V.ret15.values; T[f'{prefixe}_ret60'] = V.ret60.values
sens = np.where(T.side_candidate == 'buy', 1, -1)
T['divergence_xau_jpy_60'] = T.ret_60s_oriente + T.jpy_ret60 * 10 * sens  # JPY cote ~150: facteur d'echelle documente
fomc = pd.Timestamp('2026-10-28 18:00')
T['heures_abs_fomc'] = (T.ts_candidate - fomc).dt.total_seconds().abs() / 3600
T['pres_fomc_24h'] = (np.minimum(T.heures_abs_fomc, 24 * 30))
CONFIGS = {'1_xau_seul': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20'],
           '2_xau+volatilite': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20', 'range_15m', 'range_5m', 'spread', 'vol_15m'],
           '3_xau+macro': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20', 'pres_fomc_24h'],
           '4_xau+intermarche+vol': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20', 'range_15m', 'range_5m', 'spread', 'vol_15m', 'jpy_ret15', 'jpy_ret60', 'xag_ret15', 'xag_ret60', 'divergence_xau_jpy_60'],
           '5_combinaison': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20', 'range_15m', 'range_5m', 'spread', 'vol_15m', 'jpy_ret15', 'jpy_ret60', 'xag_ret15', 'xag_ret60', 'divergence_xau_jpy_60', 'pres_fomc_24h']}
dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]; test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')]
lignes = []
for nom, cols in CONFIGS.items():
    dd = dev.dropna(subset=cols); tt = test.dropna(subset=cols)
    mu, sd = dd[cols].mean(), dd[cols].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dd[cols] - mu) / sd, dd.imitation_label)
    a_dev = roc_auc_score(dd.imitation_label, m.predict_proba((dd[cols] - mu) / sd)[:, 1])
    a_test = roc_auc_score(tt.imitation_label, m.predict_proba((tt[cols] - mu) / sd)[:, 1])
    lignes.append({'configuration': nom, 'features': len(cols), 'auc_dev': round(float(a_dev), 3), 'auc_test': round(float(a_test), 3)})
    print(nom, lignes[-1])
R = pd.DataFrame(lignes); R.to_csv(O / 'INFORMATION_VALUE_COMPARISON.csv', index=False)
T.to_csv(O / 'candidates_with_context.csv', index=False)
