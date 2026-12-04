#!/usr/bin/env python3
"""AB-118 phase finale: test lu UNE fois, hasard, stabilite,
A/B/A+B, significativite corrigee."""
import json, math, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ab_moteur import charger, prep_B, trades_B, appliquer_plafond, metriques_B, O
from prop_moteur import sleeve as sleeve_A_prop
DATA = {k: prep_B(D) for k, D in charger().items()}
T = pd.read_csv(O / 'ab_trades_B.csv')
res = {}
for seg in ('dev', 'val', 'test'):
    S = T[T.segment == seg]
    res[f'B_{seg}'] = {'tous': metriques_B(S), 'par_indice': {k: metriques_B(g) for k, g in S.groupby('indice')}}
    print('B', seg, res[f'B_{seg}']['tous'], flush=True)
res['B_total'] = metriques_B(T)
res['B_par_annee'] = {str(a): metriques_B(g) for a, g in T.groupby('annee')}
res['B_par_indice_total'] = {k: metriques_B(g) for k, g in T.groupby('indice')}
res['B_annees_crise_par_indice'] = {}
for a in (2015, 2016, 2018, 2020, 2022):
    S = T[T.annee == a]
    res['B_annees_crise_par_indice'][str(a)] = {'tous': metriques_B(S), 'par_indice': {k: metriques_B(g) for k, g in S.groupby('indice')}}
    print('annee', a, res['B_annees_crise_par_indice'][str(a)]['tous'], flush=True)
# significativite val+test
vt = T[T.segment.isin(['val', 'test'])].R2x.values
tstat = float(vt.mean() / (vt.std(ddof=1) / np.sqrt(len(vt))))
p_norm = math.erfc(abs(tstat) / math.sqrt(2))
res['significativite'] = {'t': round(tstat, 2), 'p_approx': p_norm, 'seuil_0.05/118': 0.05 / 118, 'survit_seuil_corrige': bool(p_norm < 0.05 / 118 and vt.mean() > 0)}
print('significativite:', res['significativite'], flush=True)
# hasard conditionne (val+test)
rng = np.random.default_rng(20260901)
def trade_force(D, e, seuil=10):
    o = D.o.values.astype(float); c = D.c.values.astype(float); l = D.l.values.astype(float)
    entree = float(o[e]); atr = float(D.atr14.iloc[e - 1])
    if not np.isfinite(atr) or atr <= 0: return None
    stop = entree - 3 * atr; dist = entree - stop; d = e; n = len(D)
    while d < n:
        if float(o[d]) < stop and d > e: sortie, motif = float(o[d]), 'GAP'; break
        if float(l[d]) <= stop: sortie, motif = stop, 'STOP'; break
        if c[d] > D.ma5.iloc[d]:
            sortie = float(o[d + 1]) if d + 1 < n else float(c[d]); d = d + 1 if d + 1 < n else d; break
        if d - e + 1 >= 7:
            sortie = float(o[d + 1]) if d + 1 < n else float(c[d]); d = d + 1 if d + 1 < n else d; break
        d += 1
    else:
        return None
    nuits = max(1, d - e)
    R = (sortie - entree) / dist - (2 * 4 / 10000 + nuits * 0.05 / 252) * entree / dist
    return d, float(R)
reel_vt = float(vt.mean()); tirages = []
compte = {k: int(((T.segment.isin(['val', 'test'])) & (T.indice == k)).sum()) for k in DATA}
for _ in range(1000):
    vals = []
    for indice, D in DATA.items():
        elig = np.where((D.c.values > D.ma200.values) & np.isfinite(D.ma200.values))[0]
        elig = [e for e in elig if e >= 201 and e < len(D) - 1]
        pris = 0; curseur = 201
        garde = 0
        while pris < compte[indice] and garde < 10000:
            garde += 1
            cand = [e for e in elig if e >= curseur]
            if not cand: break
            e = int(rng.choice(cand)) + 1
            if e >= len(D): break
            out = trade_force(D, e)
            if out is None: curseur = e + 1; continue
            d, R = out; vals.append(R); pris += 1; curseur = d + 1
    tirages.append(float(np.mean(vals)) if vals else np.nan)
tirages = np.array(tirages)
res['hasard'] = {'esperance_reelle_valtest': round(reel_vt, 4), 'p90': round(float(np.nanpercentile(tirages, 90)), 4),
                 'percentile': round(float((tirages < reel_vt).mean() * 100), 1)}
print('hasard:', res['hasard'], flush=True)
# stabilite
res['stabilite'] = {}
for nom, kw in (('V1_RSI5', {'seuil_rsi': 5}), ('V2_RSI15', {'seuil_rsi': 15}), ('V3_MA10', {'ma_sortie': 'ma10'}),
                ('V4_stop2', {'k_stop': 2.0}), ('V5_stop4', {'k_stop': 4.0})):
    Tv = pd.DataFrame(appliquer_plafond({k: trades_B(D, **kw) for k, D in DATA.items()}))
    res['stabilite'][nom] = {'n': int(len(Tv)), 'esperance_R2x': round(float(Tv.R2x.mean()), 4), 'PF': metriques_B(Tv)['profit_factor']}
    print(nom, res['stabilite'][nom], flush=True)
# A, B, A+B quotidiens
dates = sorted(set().union(*[set(D.date_et) for D in DATA.values()]))
def aligne(S):
    return S.set_index('date_et')['ret'].reindex(dates).fillna(0.0).values
A_rets = []
for k, D in DATA.items():
    A_rets.append(aligne(sleeve_A_prop(D, 0.15, 4, 0.05)))
A_port = np.mean(A_rets, axis=0)
B_daily = np.zeros(len(dates)); pos = {d: i for i, d in enumerate(dates)}
for tr in T.itertuples():
    D = DATA[tr.indice]; e, x = int(tr.idx_entree), int(tr.idx_sortie)
    w = 0.005 / (tr.dist / tr.entree)
    c = D.c.values.astype(float); l = D.l.values.astype(float)
    for d in range(e, x + 1):
        j = pos[D.date_et.iloc[d]]
        if d < x: B_daily[j] += w * (c[d] / c[d - 1] - 1) - w * 0.05 / 252
        else: B_daily[j] += w * (tr.sortie / c[d - 1] - 1)
        if d == e: B_daily[j] -= 4 / 10000 * w
        if d == x: B_daily[j] -= 4 / 10000 * w
def stats(r, nom):
    eq = np.cumprod(1 + r); ans = len(r) / 252
    out = {'rendement_annuel_pct': round(float(eq[-1] ** (1 / ans) - 1) * 100, 2), 'vol_pct': round(float(np.std(r) * np.sqrt(252) * 100), 2),
           'sharpe': round(float(np.mean(r) / np.std(r) * np.sqrt(252)), 3), 'dd_max_pct': round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 2),
           'ratio_rdt_dd': round(float(eq[-1] - 1) * 100 / abs(float((eq / np.maximum.accumulate(eq) - 1).min() * 100)), 2)}
    print(nom, out, flush=True); return out
res['A_portefeuille'] = stats(A_port, 'A')
res['B_portefeuille'] = stats(B_daily, 'B')
res['AB'] = stats(A_port + B_daily, 'A+B')
bh = []
for k, D in DATA.items():
    c = D.c.values.astype(float); r = np.full(len(c), 0.0); r[1:] = c[1:] / c[:-1] - 1 - 0.05 / 252
    bh.append(pd.Series(r, index=D.date_et).reindex(dates).fillna(0.0).values)
res['buy_hold'] = stats(np.mean(bh, axis=0), 'B&H')
(O / 'ab_resultats_finaux.json').write_text(json.dumps(res, indent=1, default=str))
print('TEST LU UNE FOIS - TERMINE')
