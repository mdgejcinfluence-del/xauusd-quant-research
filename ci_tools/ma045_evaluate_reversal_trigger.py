#!/usr/bin/env python3
"""MA-045: evaluation du trigger de retournement (parametres MA-044 v1
figes) et de la baseline MA-043 sur HFM M1, split dev/validation.
Features a la derniere bougie cloturee avant l'entree (anti-look-ahead).
Signaux generes barre par barre avec cooldown, suppression si un panier
simule du meme sens est actif (approximation M1: moteur MA-043 sur close)."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma045_compute_hfm_m1_features import charger_features
from ma043_engine import simuler_dca, CFG

O = pathlib.Path('docs/checkpoints/MA_045')
F = charger_features()
E = pd.read_csv(O / 'hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
E['feature_time'] = E.open_time_first.dt.floor('min') - pd.Timedelta(minutes=1)
lignes = []
for _, r in E.iterrows():
    if r.feature_time in F.index:
        f = F.loc[r.feature_time]
        lignes.append({'basket_id': r.basket_id, 'flow_id': r.flow_id, 'side': r.side,
                       'open_time_first': r.open_time_first, 'n_positions_final': r.n_positions_final,
                       'basket_depth_class': r.basket_depth_class, **{k: f[k] for k in
                       ['zscore_20', 'distance_to_ema_20', 'return_3m', 'return_15m', 'bars_since_low_20',
                        'bars_since_high_20', 'realized_vol_60m', 'tick_volume_1m', 'close_location', 'hour']}})
L = pd.DataFrame(lignes); L.to_csv(O / 'hfm_m1_label_features.csv', index=False)
print(f"labels avec features: {len(L)}/{len(E)}")
L['ret3_sens_trade'] = np.where(L.side == 'buy', L.return_3m, -L.return_3m)
print('part retournement 3m engage chez les vraies entrees:', round((L.ret3_sens_trade > 0).mean() * 100, 1), '%')
print(L.groupby('side')[['zscore_20', 'distance_to_ema_20', 'return_3m']].median().round(3))

# Signaux baseline MA-043 (moteur sur close, bid=ask=close declare)
bars = pd.read_parquet(O / 'hfm_m1_bars.parquet').set_index('time').sort_index()
cfg = dict(CFG); cfg['decalage_serveur_h'] = 0
paniers_b, _ = simuler_dca(bars.close.to_numpy(), bars.close.to_numpy(), bars.index, cfg=cfg)
BASE = pd.DataFrame([{'time': pd.Timestamp(p['debut']), 'side': 'buy' if p['signe'] > 0 else 'sell'} for p in paniers_b])
# Signaux retournement depuis les features (signal a la cloture de la barre, entree barre suivante)
sig = []
dernier = {}
for t, f in F.iterrows():
    if not (4 <= t.hour < 20): continue
    for side, cond in [('buy', f.zscore_20 <= -1.6 and f.distance_to_ema_20 <= -2.5 and f.return_3m > 0),
                       ('sell', f.zscore_20 >= 1.6 and f.distance_to_ema_20 >= 2.5 and f.return_3m < 0)]:
        if cond and (dernier.get(side) is None or (t - dernier[side]).total_seconds() >= 1800):
            sig.append({'time': t + pd.Timedelta(minutes=1), 'side': side}); dernier[side] = t
REV = pd.DataFrame(sig)
def evaluer(S, nom):
    sorties = {}
    for periode, masque in [('developpement', E.open_time_first < '2026-11-01'), ('validation', E.open_time_first >= '2026-11-01'), ('tout', E.open_time_first >= '2026-09-23')]:
        reels = E[masque]; detectes = 0; erreurs = []
        for _, r in reels.iterrows():
            m = S[(S.side == r.side) & (abs((S.time - r.open_time_first).dt.total_seconds()) <= 900)]
            if len(m): detectes += 1; erreurs.append(float(abs((m.time - r.open_time_first).dt.total_seconds()).min()))
        fps = 0
        for _, s in S.iterrows():
            if periode == 'developpement' and not (s.time < pd.Timestamp('2026-11-01')): continue
            if periode == 'validation' and not (s.time >= pd.Timestamp('2026-11-01')): continue
            m = reels[(reels.side == s.side) & (abs((reels.open_time_first - s.time).dt.total_seconds()) <= 900)]
            if not len(m): fps += 1
        sorties[periode] = {'recall': round(detectes / max(len(reels), 1), 3), 'detectes': detectes, 'reels': int(len(reels)),
                            'faux_signaux': fps, 'erreur_mediane_s': float(pd.Series(erreurs).median()) if erreurs else None}
    return sorties
res = {'baseline_MA043': evaluer(BASE, 'base'), 'retournement_MA044v1': evaluer(REV, 'rev')}
res['faux_positifs_base_tout'] = res['baseline_MA043']['tout']['faux_signaux']
for k in res:
    if isinstance(res[k], dict) and 'tout' in res[k]:
        res[k]['false_positive_reduction_pct'] = round((1 - res[k]['tout']['faux_signaux'] / max(res['baseline_MA043']['tout']['faux_signaux'], 1)) * 100, 1)
BASE.to_csv(O / 'baseline_signals_hfm.csv', index=False); REV.to_csv(O / 'reversal_signals_hfm.csv', index=False)
(O / 'TRIGGER_EVALUATION.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
print(json.dumps(res, indent=1, default=str))
# Negatifs reversal (signaux sans entree reelle proche)
neg = []
for _, s in REV.iterrows():
    m = E[(E.side == s.side) & (abs((E.open_time_first - s.time).dt.total_seconds()) <= 900)]
    if not len(m): neg.append(s)
pd.DataFrame(neg).to_csv(O / 'hfm_m1_negative_candidates.csv', index=False)
print('negatifs reversal:', len(neg))
