#!/usr/bin/env python3
"""USTECH-TREND (spec 56f57669, test 113). Aucune anticipation:
decision a la cloture t appliquee au rendement t -> t+1."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import charger, O
D = charger()
rth = D[(D.min_et >= 570) & (D.min_et < 960)]
stats = rth.groupby('date_et').agg(vol=('vol', 'sum'), amp=('h', 'max'), bas=('l', 'min'))
jours_reels = set(stats[(stats.vol > 0) & (stats.amp > stats.bas)].index)
J = D[D.date_et.isin(jours_reels)].groupby('date_et').agg(close=('c', 'last')).reset_index()
J['ret'] = np.log(J.close / J.close.shift(1))
J['vol20'] = J.ret.rolling(20).std() * np.sqrt(252)
for L in (150, 200, 250):
    J[f'ma{L}'] = J.close.rolling(L).mean()
def simuler(L, taux_bp):
    w_act = 0.0; eq = [1.0]; rets = []; changements = 0; exposition = []
    for i in range(len(J) - 1):
        r = J.iloc[i]
        if np.isfinite(r[f'ma{L}']) and np.isfinite(r.vol20) and r.close > r[f'ma{L}']:
            w_cible = min(1.0, 0.15 / r.vol20) if r.vol20 > 0 else 1.0
        else:
            w_cible = 0.0
        cout = 0.0
        if abs(w_cible - w_act) >= 0.10:
            cout = taux_bp / 10000 * abs(w_cible - w_act); w_act = w_cible; changements += 1
        pr = w_act * float(J.ret.iloc[i + 1]) - cout
        rets.append(pr); eq.append(eq[-1] * np.exp(pr) if False else eq[-1] * (1 + pr)); exposition.append(w_act)
    dates = pd.to_datetime(J.date_et.iloc[1:])
    return pd.Series(rets, index=dates), changements, pd.Series(exposition, index=dates)
def mesures(rets):
    eq = (1 + rets).cumprod()
    dd = float((eq / eq.cummax() - 1).min() * 100)
    tot = float(eq.iloc[-1] - 1) * 100
    return {'rendement_total_pct': round(tot, 2), 'vol_ann_pct': round(float(rets.std() * np.sqrt(252) * 100), 2),
            'dd_max_pct': round(dd, 2), 'ratio_rdt_dd': round(tot / abs(dd), 2) if dd < 0 else None}
def par_annee(rets):
    out = {}
    for a, g in rets.groupby(rets.index.year):
        eq = (1 + g).cumprod(); dd = float((eq / eq.cummax() - 1).min() * 100)
        out[str(a)] = {'rendement_pct': round(float(eq.iloc[-1] - 1) * 100, 2), 'vol_ann_pct': round(float(g.std() * np.sqrt(252) * 100), 2),
                       'dd_max_pct': round(dd, 2), 'ratio': round(float(eq.iloc[-1] - 1) * 100 / abs(dd), 2) if dd < 0 else None}
    return out
bh_rets = J.ret.iloc[1:].copy(); bh_rets.index = pd.to_datetime(J.date_et.iloc[1:])
res = {'jours': len(J), 'periode': f"{J.date_et.iloc[0]} -> {J.date_et.iloc[-1]}", 'buy_hold': {**mesures(bh_rets), 'par_annee': par_annee(bh_rets), 'changements': 0}}
for L in (200, 150, 250):
    for taux in ((2, 6) if L == 200 else (2,)):
        rets, nch, expo = simuler(L, taux)
        cle = f'MA{L}_{taux}bp'
        res[cle] = {**mesures(rets), 'par_annee': par_annee(rets), 'changements': nch, 'exposition_moyenne': round(float(expo.mean()), 3)}
        print(cle, res[cle], flush=True)
print('BUY&HOLD', res['buy_hold'])
(O / 'trend_resultats.json').write_text(json.dumps(res, indent=1, default=str))
print('TERMINE')
