#!/usr/bin/env python3
"""USTECH-CAL (spec b4df5d43). Phase devval: dev+validation
seulement. Phase finale: lecture unique du test."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import charger, tf, ajouter_indicateurs, blocs_jour, executer, metriques, O
MODE = sys.argv[1]
D = charger(); B15 = ajouter_indicateurs(tf(D, '15min'), D)
blocs = blocs_jour(D)
rth_D = D[(D.min_et >= 570) & (D.min_et < 960)]
stats = rth_D.groupby('date_et').agg(vol=('vol', 'sum'), amp=('h', 'max'), bas=('l', 'min'))
jours_reels = set(stats[(stats.vol > 0) & (stats.amp > stats.bas)].index)  # CORRECTION pre-test 3: exclut jours plats week-end/feries emis par la source
jours = sorted(j for j in blocs.keys() if j in jours_reels)
# ATR 15min: derniere barre terminee avant un instant donne
B15rth = B15[(B15.min_et >= 570) & (B15.min_et < 960)]
B15s = B15rth[B15rth.date_et.isin(jours_reels)].sort_values('ts').reset_index(drop=True)  # ATR: vrais jours de bourse seulement
def atr_avant(t):
    k = B15s.ts.searchsorted(t, side='left') - 1
    return float(B15s.atr14.iloc[k]) if k >= 0 and np.isfinite(B15s.atr14.iloc[k]) else np.nan
# ensembles de jours
par_mois = {}
for d in jours: par_mois.setdefault(d[:7], []).append(d)
jours_C1 = set()
for m, ds in par_mois.items(): jours_C1.update(ds[:2]); jours_C1.update(ds[-2:])
jours_C2 = set()
for m, ds in par_mois.items():
    a, mo = int(m[:4]), int(m[5:7])
    premier = pd.Timestamp(a, mo, 1)
    vendredis = [premier + pd.Timedelta(days=int(x)) for x in range(31) if (premier + pd.Timedelta(days=int(x))).month == mo and (premier + pd.Timedelta(days=int(x))).weekday() == 4]
    v3 = vendredis[2]
    for d in ds:
        if v3 - pd.Timedelta(days=4) <= pd.Timestamp(d) <= v3: jours_C2.add(d)
def matin(jb):
    a = jb[jb.min_et == 570]; b = jb[jb.min_et == 600]
    if not len(a) or not len(b): return np.nan
    return float(b.o.iloc[0]) / float(a.o.iloc[0]) - 1
def faire(date, t_entree, side, regle):
    jb = blocs[date]
    pos = jb.index[jb.ts == t_entree]
    if not len(pos): return None
    entree_ref = float(jb.o.iloc[int(pos[0])])
    atr = atr_avant(t_entree)
    if not np.isfinite(atr) or atr <= 0: return None
    stop = entree_ref - side * atr
    tr = executer(jb, t_entree, side, stop, None)
    if tr: tr.update(regle=regle, date_et=date)
    return tr
trades = []
for date in jours:
    jb = blocs[date]
    t930 = jb.ts[jb.min_et == 570]; t1000 = jb.ts[jb.min_et == 600]
    if not len(t930): continue
    if date in jours_C1:
        tr = faire(date, t930.iloc[0], 1, 'C1')
        if tr: trades.append(tr)
    if len(t1000):
        r = matin(jb)
        if np.isfinite(r) and r != 0:
            if date in jours_C2:
                tr = faire(date, t1000.iloc[0], -1 if r > 0 else 1, 'C2')
                if tr: trades.append(tr)
            tr = faire(date, t1000.iloc[0], 1 if r > 0 else -1, 'C3')
            if tr: trades.append(tr)
T = pd.DataFrame(trades)
b1 = pd.Timestamp('2024-05-02 11:59:30'); b2 = pd.Timestamp('2025-07-02 05:59:15')
T['segment'] = ['dev' if t < b1 else ('val' if t < b2 else 'test') for t in T.t_entree]
T['annee'] = pd.to_datetime(T.date_et).dt.year; T['mois'] = pd.to_datetime(T.date_et).dt.strftime('%Y-%m')
meta = {'jours_C1': sorted(jours_C1), 'jours_C2': sorted(jours_C2), 'jours_tous': jours}
if MODE == 'devval':
    T.to_csv(O / 'cal_trades.csv', index=False)
    (O / 'cal_meta.json').write_text(json.dumps(meta))
    print('trades par regle (comptage):', T.groupby('regle').size().to_dict())
    res = {}
    for regle in ('C1', 'C2', 'C3'):
        S = T[T.regle == regle]
        res[regle] = {'dev': metriques(S[S.segment == 'dev']), 'val': metriques(S[S.segment == 'val'])}
        for seg in ('dev', 'val'):
            m = res[regle][seg]
            print(regle, seg, 'n', m['n'], 'espR2x', m['esperance_R'], 'PF', m['profit_factor'], 'win%', m['taux_reussite'], 'pire', m['pire_trade_R'], 'DD1', m['dd_1'], flush=True)
    (O / 'cal_devval.json').write_text(json.dumps(res, indent=1, default=str))
    print('DEVVAL TERMINE (test non lu)')
