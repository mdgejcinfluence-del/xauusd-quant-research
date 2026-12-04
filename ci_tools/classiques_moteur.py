#!/usr/bin/env python3
"""CLASSIQUES-121 moteur (spec 754c1f50). Parametres publies."""
import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import charger_D1, O
from ptf_moteur import charger_usdjpy
def charger():
    return {'USTECH': charger_D1('USATECHIDXUSD'), 'US500': charger_D1('USA500IDXUSD'),
            'DAX': charger_D1('DEUIDXEUR'), 'USDJPY': charger_usdjpy()}
def prep(D):
    D = D.reset_index(drop=True)
    c = D.c.values.astype(float)
    logr = np.full(len(c), np.nan); logr[1:] = np.log(c[1:] / c[:-1])
    D['logr'] = logr
    D['vol20'] = (pd.Series(logr).rolling(20).std() * np.sqrt(252)).values
    cs = pd.Series(c); D['mom252'] = np.log(cs / cs.shift(252)).values
    return D
def appliquer(D, cible, taux_bp=4, swap=0.05):
    """cible[t] decide a la cloture t, applique au rendement t+1."""
    c = D.c.values.astype(float); low = D.l.values.astype(float); high = D.h.values.astype(float)
    w = np.zeros(len(c)); w[1:] = cible[:-1]
    cout = np.zeros(len(c))
    prev = np.concatenate([[0.0], cible[:-1]])
    prev2 = np.concatenate([[0.0, 0.0], cible[:-2]]) if len(c) >= 2 else prev
    cout[1:] = taux_bp / 10000 * np.abs(prev[1:] - prev2[1:]) if len(c) > 2 else 0.0
    ret = np.zeros(len(c)); lowr = np.zeros(len(c))
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    adv = np.where(w >= 0, low, high); radv = np.zeros(len(c)); radv[1:] = adv[1:] / c[:-1] - 1
    ret = w * r - cout - np.abs(w) * swap / 252
    lowr = w * radv - cout - np.abs(w) * swap / 252
    ret[0] = 0.0; lowr[0] = 0.0
    return pd.DataFrame({'date_et': D.date_et, 'ret': ret, 'ret_low': lowr, 'w': w})
def sleeve_S1(D):
    cible = np.where(np.isfinite(D.mom252) & np.isfinite(D.vol20) & (D.vol20 > 0),
                     np.sign(D.mom252) * np.minimum(1.0, 0.15 / D.vol20), 0.0)
    return appliquer(D, np.where(np.isfinite(cible), cible, 0.0))
def sleeve_S3(DATA):
    A = DATA['USTECH'].set_index('date_et'); B = DATA['US500'].set_index('date_et')
    J = pd.DataFrame({'ca': A.c, 'cb': B.c, 'la': A.l, 'lb': B.l, 'ha': A.h, 'hb': B.h}).dropna().reset_index()
    spread = np.log(J.ca / J.cb)
    ma = spread.rolling(60).mean(); sd = spread.rolling(60).std()
    z = (spread - ma) / sd
    ra = np.zeros(len(J)); ra[1:] = J.ca.values[1:] / J.ca.values[:-1] - 1
    rb = np.zeros(len(J)); rb[1:] = J.cb.values[1:] / J.cb.values[:-1] - 1
    rspread = ra - rb
    vol_spread = pd.Series(rspread).rolling(20).std() * np.sqrt(252)
    pos = np.zeros(len(J)); etat = 0; z_ent = 0.0
    trades = []
    for t in range(len(J)):
        if etat == 0 and np.isfinite(z.iloc[t]) and abs(z.iloc[t]) > 2:
            etat = -1 if z.iloc[t] > 0 else 1; z_ent = z.iloc[t]; trades.append({'entree_idx': t, 'sens': etat})
        elif etat != 0:
            if (etat == 1 and z.iloc[t] >= 0) or (etat == -1 and z.iloc[t] <= 0) or abs(z.iloc[t]) > 3.5:
                trades[-1]['sortie_idx'] = t; etat = 0
        pos[t] = etat * (min(1.0, 0.15 / vol_spread.iloc[t]) if np.isfinite(vol_spread.iloc[t]) and vol_spread.iloc[t] > 0 else 0.0) if etat != 0 else 0.0
    if trades and 'sortie_idx' not in trades[-1]: trades[-1]['sortie_idx'] = len(J) - 1
    w = np.zeros(len(J)); w[1:] = pos[:-1]
    cout = np.zeros(len(J)); cout[1:] = 4 / 10000 * np.abs(w[1:] - np.concatenate([[0], w[:-2]])) * 1.0
    ret = 0.5 * w * rspread - cout - np.abs(w) * 0.05 / 252
    S = pd.DataFrame({'date_et': J.date_et, 'ret': ret, 'ret_low': ret.copy(), 'w': w})
    return S, trades, J
def stats(r):
    r = np.asarray(r, dtype=float)
    if len(r) == 0 or np.std(r) == 0: return {'n': 0, 'esperance_j': 0.0, 'sharpe': 0.0, 'dd_pct': 0.0, 'total_pct': 0.0}
    eq = np.cumprod(1 + r)
    return {'n': int(len(r)), 'esperance_j': round(float(np.mean(r)), 6),
            'sharpe': round(float(np.mean(r) / np.std(r) * np.sqrt(252)), 3),
            'dd_pct': round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 2),
            'total_pct': round(float(eq[-1] - 1) * 100, 2),
            'vol_pct': round(float(np.std(r) * np.sqrt(252) * 100), 2)}
def pf_episodes(S):
    ep = []; acc = 1.0; en = False; signe = 0
    for r in S.itertuples():
        if r.w != 0 and np.sign(r.w) == signe or (r.w != 0 and not en):
            if en and np.sign(r.w) != signe: ep.append(acc - 1); acc = 1.0
            acc *= (1 + r.ret); en = True; signe = np.sign(r.w)
        elif en:
            ep.append(acc - 1); acc = 1.0; en = False
    if en: ep.append(acc - 1)
    ep = np.array(ep)
    if not len(ep): return None, 0
    gp = ep[ep > 0].sum(); gl = -ep[ep < 0].sum()
    return (round(float(gp / gl), 3) if gl > 0 else None), int(len(ep))
