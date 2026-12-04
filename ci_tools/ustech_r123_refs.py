#!/usr/bin/env python3
"""References hasard conditionne (validation seule, test verrouille)
+ buy & hold. Graine figee 20260901."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import charger, tf, ajouter_indicateurs, contexte_jour, blocs_arrays, executer_np, O
rng = np.random.default_rng(20260901)
D = charger(); B15 = ajouter_indicateurs(tf(D, '15min'), D); J = contexte_jour(D, B15)
A = blocs_arrays(D); T = pd.read_csv(O / 'r123_trades.csv', parse_dates=['t_entree'])
T['min_entree'] = T.t_entree.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.hour * 60 + T.t_entree.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.minute
# pools de jours eligibles par regle
jours_R1 = [(d, 1 if J.close_j.loc[d] > J.ema50.loc[d] else -1) for d in J.index if d in A and np.isfinite(J.ema50.loc[d])]
jours_R2 = [(d, 1) for d in J.index if d in A and np.isfinite(J.ema200.loc[d]) and J.close_j.loc[d] > J.ema200.loc[d]]
jours_R3 = []
for d, a in A.items():
    m = (a['min_et'] >= 570) & (a['min_et'] <= 600)
    p600 = np.where(a['min_et'] == 600)[0]
    if m.sum() < 30 or not len(p600): continue
    r = a['o'][p600[0]] / a['o'][m][0] - 1
    if abs(r) > 0.003: jours_R3.append((d, 1 if r > 0 else -1))
POOLS = {'R1': jours_R1, 'R2': jours_R2, 'R3': jours_R3}
res = {}
for regle in ('R1', 'R2', 'R3'):
    V = T[(T.regle == regle) & (T.segment == 'val')].reset_index(drop=True)
    pool = POOLS[regle]; duree = 120 if regle == 'R2' else None
    tirages = []
    for _ in range(1000):
        vals = []
        for tr in V.itertuples():
            d, side = pool[rng.integers(len(pool))]
            cible_dist = abs(tr.cible_prix - tr.entree) if pd.notna(tr.cible_prix) else None
            v = executer_np(A[d], int(tr.min_entree), int(side), float(tr.stop_dist), cible_dist, duree_max_min=duree)
            if v is not None: vals.append(v)
        tirages.append(float(np.mean(vals)) if vals else np.nan)
    tirages = np.array(tirages); reelle = float(V.R2x.mean())
    res[regle] = {'esperance_val_reelle': round(reelle, 4), 'p90_hasard': round(float(np.nanpercentile(tirages, 90)), 4),
                  'percentile_reelle': round(float((tirages < reelle).mean() * 100), 1), 'n_val': int(len(V)), 'jours_pool': len(pool)}
    print(regle, res[regle], flush=True)
R = D[(D.min_et >= 570) & (D.min_et < 960)]
res['buy_hold'] = {'debut': float(R.c.iloc[0]), 'fin': float(R.c.iloc[-1]), 'variation_pct': round(float(R.c.iloc[-1] / R.c.iloc[0] - 1) * 100, 2),
                   'periode': f"{R.date_et.iloc[0]} -> {R.date_et.iloc[-1]}"}
(O / 'r123_references_val.json').write_text(json.dumps(res, indent=1))
print('REFERENCES TERMINEES')
