#!/usr/bin/env python3
"""CLASSIQUES run. Mode devval: dev+validation. Mode final: test
lu une fois + verdicts."""
import json, math, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from classiques_moteur import charger, prep, sleeve_S1, sleeve_S3, appliquer, stats, pf_episodes, O
MODE = sys.argv[1]
DATA = {k: prep(D) for k, D in charger().items()}
B1, B2 = '2019-05-24', '2022-12-27'
def segment(d): return 'dev' if d < B1 else ('val' if d < B2 else 'test')
def aligne(S, dates, col='ret'):
    return S.set_index('date_et')[col].reindex(dates).fillna(0.0).values
# ---- S1
dates1 = sorted(set().union(*[set(D.date_et) for D in DATA.values()]))
S1_par = {k: sleeve_S1(D) for k, D in DATA.items()}
S1_port = pd.DataFrame({'date_et': dates1, 'ret': np.mean([aligne(S, dates1) for S in S1_par.values()], axis=0),
                        'w': np.mean([aligne(S, dates1, 'w') for S in S1_par.values()], axis=0)})
# ---- S2 dual momentum
IDX = ['USTECH', 'US500', 'DAX']
dates2 = sorted(set().union(*[set(DATA[k].date_et) for k in IDX]))
rets_idx = {}
for k in IDX:
    c = DATA[k].c.values.astype(float); r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    rets_idx[k] = pd.Series(r, index=DATA[k].date_et).reindex(dates2).fillna(0.0).values
par_date = {k: DATA[k].set_index('date_et') for k in IDX}
ret2 = np.zeros(len(dates2)); w2 = np.zeros(len(dates2)); choix_log = []
courant = (None, 0.0)
for j, d in enumerate(dates2):
    if j > 0 and d[:7] != dates2[j - 1][:7]:
        veille = dates2[j - 1]; meilleur, bw = None, 0.0
        for k in IDX:
            sous = par_date[k][par_date[k].index <= veille]
            if len(sous) and np.isfinite(sous.mom252.iloc[-1]) and sous.mom252.iloc[-1] > bw:
                bw = sous.mom252.iloc[-1]; meilleur = k
        nouveau = (meilleur, min(1.0, 0.15 / par_date[meilleur].vol20[par_date[meilleur].index <= veille].iloc[-1]) if meilleur and np.isfinite(par_date[meilleur].vol20[par_date[meilleur].index <= veille].iloc[-1]) else 0.0)
        if nouveau[0] != courant[0]:
            cout = 4 / 10000 * (courant[1] + nouveau[1])
        else:
            cout = 4 / 10000 * abs(nouveau[1] - courant[1])
        ret2[j] -= cout; courant = nouveau; choix_log.append((d, meilleur))
    k, w = courant
    w2[j] = w
    if k: ret2[j] += w * rets_idx[k][j] - w * 0.05 / 252
S2_port = pd.DataFrame({'date_et': dates2, 'ret': ret2, 'w': w2})
# ---- S3 paires
S3_port, trades3, J3 = sleeve_S3(DATA)
SERIES = {'S1_TSMOM': S1_port, 'S2_DUAL': S2_port, 'S3_PAIRES': S3_port}
# buy & hold references
def buyhold(marches, dates):
    rs = []
    for k in marches:
        c = DATA[k].c.values.astype(float); r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1 - 0.05 / 252
        rs.append(pd.Series(r, index=DATA[k].date_et).reindex(dates).fillna(0.0).values)
    return np.mean(rs, axis=0)
BH = {'S1_TSMOM': stats(buyhold(list(DATA.keys()), dates1)), 'S2_DUAL': stats(buyhold(IDX, dates2)), 'S3_PAIRES': stats(buyhold(['USTECH', 'US500'], list(S3_port.date_et)))}
res = {'buy_hold': BH, 'strategies': {}}
segs = ('dev', 'val') if MODE == 'devval' else ('dev', 'val', 'test')
for nom, S in SERIES.items():
    S = S.copy(); S['segment'] = [segment(d) for d in S.date_et]
    ent = {}
    for seg in segs:
        X = S[S.segment == seg]
        pf, nep = pf_episodes(X)
        ent[seg] = {**stats(X.ret.values), 'pf_episodes': pf, 'n_episodes': nep}
    if MODE == 'final':
        X = S[S.segment.isin(['val', 'test'])].ret.values
        tstat = float(X.mean() / (X.std(ddof=1) / np.sqrt(len(X)))) if X.std() > 0 else 0.0
        ent['t_valtest'] = {'t': round(tstat, 2), 'p_approx': math.erfc(abs(tstat) / math.sqrt(2)), 'seuil': 0.05 / 123}
        ent['total'] = {**stats(S.ret.values), 'pf_episodes': pf_episodes(S)[0], 'n_episodes': pf_episodes(S)[1]}
    res['strategies'][nom] = ent
    print(nom, {s: (ent[s]['esperance_j'], ent[s]['sharpe'], ent[s]['pf_episodes']) for s in segs}, 'B&H sharpe:', BH[nom]['sharpe'], flush=True)
if MODE == 'final':
    res['S1_par_marche'] = {}
    for k, S in S1_par.items():
        SS = S.copy(); SS['segment'] = [segment(d) for d in SS.date_et]
        res['S1_par_marche'][k] = {seg: stats(SS[SS.segment == seg].ret.values) for seg in ('dev', 'val', 'test')}
    res['S3_trades'] = {'n': len(trades3)}
(O / f'classiques_{MODE}.json').write_text(json.dumps(res, indent=1, default=str))
print(MODE.upper(), 'TERMINE')
