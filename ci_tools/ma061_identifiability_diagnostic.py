#!/usr/bin/env python3
"""MA-061 Axes B+E: (B) trois groupes de seeds (v2 couverts,
ajoutes par DENSE, toujours manques) compares sur les features
M1 de MA-060; (E) separabilite statistique candidats proches
des seeds contre autres candidats: AUC univariees et par
groupes de features, dev contre test, limites de taille."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
O = pathlib.Path('docs/checkpoints/MA_061'); O.mkdir(parents=True, exist_ok=True)
# --- Axe B
D = pd.read_csv('docs/checkpoints/MA_060/seed_coverage_features.csv', parse_dates=['entry_time'])
DN = pd.read_csv('docs/checkpoints/MA_060/dense_excursion_candidates.csv', parse_dates=['ts_candidate'])
def dist_min(t, cote, C):
    m = C[C.side_candidate == cote]
    return (m.ts_candidate - t).dt.total_seconds().abs().min() if len(m) else np.nan
D['dist_dense_s'] = [dist_min(t, s, DN) for t, s in zip(D.entry_time, D.side)]
D['groupe'] = np.where(D.couvert_60s, 'v2_couvert', np.where(D.dist_dense_s <= 60, 'dense_ajoute', 'toujours_manque'))
D.to_csv(O / 'seed_three_groups.csv', index=False)
print(D.groupe.value_counts().to_dict())
G = D.groupby('groupe')[['dist_ema_oriente', 'ret5_oriente', 'ret15_oriente', 'zscore_20', 'range_5m', 'range_15m', 'bar_range', 'minutes_depuis_panier_precedent_meme_flux']].median(numeric_only=True).round(3)
G.to_csv(O / 'three_groups_medians.csv'); print(G.to_string())
# --- Axe E
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T = T[~T.ambigu].dropna(subset=['ret_5s','ret_15s','ret_30s','ret_60s','bounce_5m','drop_5m','range_15m','range_5m','dist_ema20','spread','vol_15m','hour','seconde','signe','bounce_orientee','ret_60s_oriente','dist_ema_oriente'])
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'range_15m', 'range_5m', 'dist_ema20', 'spread', 'vol_15m', 'hour', 'seconde', 'signe', 'bounce_orientee', 'ret_60s_oriente', 'dist_ema_oriente']
GROUPES = {'prix_structure': ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'dist_ema20', 'bounce_orientee', 'ret_60s_oriente', 'dist_ema_oriente'],
           'volatilite_spread': ['range_15m', 'range_5m', 'spread', 'vol_15m'], 'temps': ['hour', 'seconde', 'signe'], 'tout': FEAT}
dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]; test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')]
lignes = []
for nom, cols in GROUPES.items():
    mu, sd = dev[cols].mean(), dev[cols].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[cols] - mu) / sd, dev.imitation_label)
    for per, d in [('dev', dev), ('test', test)]:
        p = m.predict_proba((d[cols] - mu) / sd)[:, 1]
        lignes.append({'groupe_features': nom, 'periode': per, 'n': int(len(d)), 'positifs': int(d.imitation_label.sum()),
                       'auc': round(float(roc_auc_score(d.imitation_label, p)), 3) if d.imitation_label.nunique() > 1 else None})
uni = []
for c in FEAT:
    try: uni.append({'feature': c, 'auc_dev': round(float(roc_auc_score(dev.imitation_label, dev[c])), 3)})
    except Exception: pass
U = pd.DataFrame(uni).sort_values('auc_dev', key=lambda s: (s - .5).abs(), ascending=False)
U.to_csv(O / 'univariate_auc.csv', index=False)
R = pd.DataFrame(lignes); R.to_csv(O / 'group_separability.csv', index=False); print(R.to_string()); print(U.head(8).to_string())
print('positifs totaux:', int(T.imitation_label.sum()), '| dev:', int(dev.imitation_label.sum()), '| test:', int(test.imitation_label.sum()))
