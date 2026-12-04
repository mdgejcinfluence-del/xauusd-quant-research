#!/usr/bin/env python3
"""Hasard conditionne CAL (validation seule). Graine 20260901."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import charger, blocs_arrays, executer_np, O
rng = np.random.default_rng(20260901)
D = charger(); A = blocs_arrays(D)
meta = json.loads((O / 'cal_meta.json').read_text())
tous = meta['jours_tous']; C1, C2 = set(meta['jours_C1']), set(meta['jours_C2'])
T = pd.read_csv(O / 'cal_trades.csv', parse_dates=['t_entree'])
T['min_entree'] = T.t_entree.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.hour * 60 + T.t_entree.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.minute
def r_matin(a):
    p0 = np.where(a['min_et'] == 570)[0]; p1 = np.where(a['min_et'] == 600)[0]
    if not len(p0) or not len(p1): return np.nan
    return a['o'][p1[0]] / a['o'][p0[0]] - 1
pool_hors_C1 = [d for d in tous if d not in C1]
pool_hors_C2 = [d for d in tous if d not in C2]
res = {}
for regle in ('C1', 'C2', 'C3'):
    V = T[(T.regle == regle) & (T.segment == 'val')].reset_index(drop=True)
    tirages = []
    for _ in range(1000):
        vals = []
        for tr in V.itertuples():
            if regle == 'C1':
                d = pool_hors_C1[rng.integers(len(pool_hors_C1))]; side = 1
            elif regle == 'C2':
                d = pool_hors_C2[rng.integers(len(pool_hors_C2))]; r = r_matin(A[d])
                if not np.isfinite(r) or r == 0: continue
                side = -1 if r > 0 else 1
            else:
                d = tous[rng.integers(len(tous))]; side = 1 if rng.random() < 0.5 else -1
            v = executer_np(A[d], int(tr.min_entree), int(side), float(tr.stop_dist), None)
            if v is not None: vals.append(v)
        tirages.append(float(np.mean(vals)) if vals else np.nan)
    tirages = np.array(tirages); reelle = float(V.R2x.mean())
    res[regle] = {'esperance_val_reelle': round(reelle, 4), 'p90_hasard': round(float(np.nanpercentile(tirages, 90)), 4),
                  'percentile_reelle': round(float((tirages < reelle).mean() * 100), 1), 'n_val': int(len(V))}
    print(regle, res[regle], flush=True)
(O / 'cal_references_val.json').write_text(json.dumps(res, indent=1))
print('REFERENCES TERMINEES')
