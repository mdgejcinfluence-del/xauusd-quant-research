#!/usr/bin/env python3
"""AB-118 moteur B (spec 1682ead6) + assemblage A+B."""
import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import charger_D1, sleeve as sleeve_A_prop, O
def charger():
    return {'USTECH': charger_D1('USATECHIDXUSD'), 'US500': charger_D1('USA500IDXUSD'), 'DAX': charger_D1('DEUIDXEUR')}
def prep_B(D):
    D = D.reset_index(drop=True)
    c = D.c.astype(float)
    tr = pd.concat([D.h - D.l, (D.h - D.c.shift()).abs(), (D.l - D.c.shift()).abs()], axis=1).max(axis=1)
    D['atr14'] = tr.ewm(alpha=1/14, adjust=False).mean().values
    D['ma200'] = c.rolling(200).mean().values
    D['ma5'] = c.rolling(5).mean().values
    D['ma10'] = c.rolling(10).mean().values
    delta = c.diff(); gain = delta.clip(lower=0).ewm(alpha=1/2, adjust=False).mean(); perte = (-delta.clip(upper=0)).ewm(alpha=1/2, adjust=False).mean()
    D['rsi2'] = (100 - 100 / (1 + gain / perte.replace(0, np.nan))).values
    return D
def trades_B(D, seuil_rsi=10, ma_sortie='ma5', k_stop=3.0):
    """Trades d'un indice (avant plafond de concurrence)."""
    c = D.c.values.astype(float); o = D.o.values.astype(float); l = D.l.values.astype(float)
    trades = []; i = 200
    n = len(D)
    while i < n - 1:
        if not (np.isfinite(D.ma200.iloc[i]) and np.isfinite(D.rsi2.iloc[i]) and c[i] > D.ma200.iloc[i] and D.rsi2.iloc[i] < seuil_rsi):
            i += 1; continue
        e = i + 1; entree = float(o[e]); atr = float(D.atr14.iloc[i])
        if not np.isfinite(atr) or atr <= 0: i += 1; continue
        stop = entree - k_stop * atr; dist = entree - stop
        sortie = None; motif = None; d = e
        while d < n:
            if float(o[d]) < stop and d > e:
                sortie, motif = float(o[d]), 'GAP'; break
            if float(l[d]) <= stop:
                sortie, motif = stop, 'STOP'; break
            jours = d - e + 1
            if c[d] > D[ma_sortie].iloc[d]:
                if d + 1 < n: sortie, motif = float(o[d + 1]), 'MA'
                else: sortie, motif = float(c[d]), 'FIN'
                d = d + 1 if d + 1 < n else d
                break
            if jours >= 7:
                if d + 1 < n: sortie, motif = float(o[d + 1]), 'TEMPS'
                else: sortie, motif = float(c[d]), 'FIN'
                d = d + 1 if d + 1 < n else d
                break
            d += 1
        if sortie is None: break
        nuits = max(1, d - e)
        tr = {'indice': None, 't_signal': D.date_et.iloc[i], 't_entree': D.date_et.iloc[e], 't_sortie': D.date_et.iloc[d],
              'entree': entree, 'sortie': sortie, 'dist': dist, 'motif': motif, 'jours': int(d - e + 1), 'nuits': int(nuits),
              'R_brut': float((sortie - entree) / dist), 'idx_entree': e, 'idx_sortie': d}
        for nom, bp, swap in (('R1x', 2, 0.05), ('R2x', 4, 0.05), ('Rrob', 6, 0.05), ('R2x_s3', 4, 0.03), ('R2x_s7', 4, 0.07)):
            tr[nom] = float(tr['R_brut'] - (2 * bp / 10000 + nuits * swap / 252) * entree / dist)
        trades.append(tr); i = d + 1
    return trades
def appliquer_plafond(par_indice):
    """Au plus 2 positions B simultanees; priorite USTECH>US500>DAX.
    Un trade ignore ne regenere pas de signal (declare)."""
    tous = []
    for priorite, indice in enumerate(('USTECH', 'US500', 'DAX')):
        for tr in par_indice[indice]:
            tr['indice'] = indice; tr['priorite'] = priorite; tous.append(tr)
    tous.sort(key=lambda x: (x['t_entree'], x['priorite']))
    acceptes, ouverts = [], []
    for tr in tous:
        ouverts = [a for a in ouverts if a['t_sortie'] >= tr['t_entree']]
        if len(ouverts) >= 2: continue
        acceptes.append(tr); ouverts.append(tr)
    return acceptes
def metriques_B(T, col='R2x'):
    if not len(T): return {'n': 0}
    R = T[col]
    gp = R[R > 0].sum(); gl = -R[R < 0].sum()
    courbe = R.cumsum(); pic = courbe.cummax()
    return {'n': int(len(T)), 'taux_reussite': round(float((R > 0).mean() * 100), 1),
            'profit_factor': round(float(gp / gl), 3) if gl > 0 else None,
            'esperance_R': round(float(R.mean()), 4), 'pire_trade_R': round(float(R.min()), 2),
            'dd_R': round(float((courbe - pic).min()), 2), 'duree_moy_j': round(float(T.jours.mean()), 2)}
