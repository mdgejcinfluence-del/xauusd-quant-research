#!/usr/bin/env python3
"""PORTEFEUILLE-115 moteur (spec 31eb5950). Sleeves A/B/C D1,
memes parametres sur tous les marches."""
import glob, pathlib
import numpy as np, pandas as pd
import sys
sys.path.insert(0, 'ci_tools')
from prop_moteur import charger_D1, simuler_fenetres, simuler_bootstrap, O
EDGE = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE')
def charger_usdjpy():
    fichiers = sorted(glob.glob(str(EDGE / 'bars/BARS_USDJPY_*.csv.gz')))
    frames = []
    for f in fichiers:
        d = pd.read_csv(f, usecols=['ts', 'bid_o', 'bid_h', 'bid_l', 'bid_c', 'ask_o', 'ask_h', 'ask_l', 'ask_c'], parse_dates=['ts'])
        frames.append(d)
    M = pd.concat(frames).drop_duplicates('ts').sort_values('ts')
    M['o'] = (M.bid_o + M.ask_o) / 2; M['h'] = (M.bid_h + M.ask_h) / 2; M['l'] = (M.bid_l + M.ask_l) / 2; M['c'] = (M.bid_c + M.ask_c) / 2
    M['et'] = M.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    M['date_et'] = M.et.dt.date.astype(str)
    g = M.groupby('date_et')
    D = pd.DataFrame({'date_et': g.size().index, 'o': g.o.first().values, 'h': g.h.max().values, 'l': g.l.min().values,
                      'c': g.c.last().values, 'nb': g.size().values})
    return D[D.nb > 1000].reset_index(drop=True)
def charger_marches():
    return {'USTECH': charger_D1('USATECHIDXUSD'), 'US500': charger_D1('USA500IDXUSD'),
            'DAX': charger_D1('DEUIDXEUR'), 'USDJPY': charger_usdjpy()}
def prep(D):
    D = D.reset_index(drop=True)
    c = D.c.values.astype(float)
    logr = np.full(len(c), np.nan); logr[1:] = np.log(c[1:] / c[:-1])
    D['logr'] = logr
    D['vol20'] = (pd.Series(logr).rolling(20).std() * np.sqrt(252)).values
    tr = pd.concat([D.h - D.l, (D.h - D.c.shift()).abs(), (D.l - D.c.shift()).abs()], axis=1).max(axis=1)
    D['atr20'] = tr.ewm(alpha=1/20, adjust=False).mean().values
    for L in (40, 50, 60, 160, 200, 240):
        D[f'ma{L}'] = D.c.rolling(L).mean().values
    D['hh55'] = D.h.rolling(55).max().shift(1).values; D['ll55'] = D.l.rolling(55).min().shift(1).values
    D['hh44'] = D.h.rolling(44).max().shift(1).values; D['ll44'] = D.l.rolling(44).min().shift(1).values
    D['hh66'] = D.h.rolling(66).max().shift(1).values; D['ll66'] = D.l.rolling(66).min().shift(1).values
    D['hh20'] = D.h.rolling(20).max().shift(1).values; D['ll20'] = D.l.rolling(20).min().shift(1).values
    D['hh16'] = D.h.rolling(16).max().shift(1).values; D['ll16'] = D.l.rolling(16).min().shift(1).values
    D['hh24'] = D.h.rolling(24).max().shift(1).values; D['ll24'] = D.l.rolling(24).min().shift(1).values
    return D
def _finaliser(D, w, couts, swap):
    """w[t] = poids detenu pendant le jour t (decide en t-1).
    couts[t] = cout de transaction applique au jour t."""
    c = D.c.values.astype(float); low = D.l.values.astype(float); high = D.h.values.astype(float)
    ret = np.full(len(c), np.nan); lowr = np.full(len(c), np.nan)
    signe = np.sign(w)
    adv = np.where(signe >= 0, low, high)  # extreme adverse du jour
    for t in range(1, len(c)):
        if w[t] == 0 and couts[t] == 0:
            ret[t] = 0.0; lowr[t] = 0.0; continue
        ret[t] = w[t] * (c[t] / c[t - 1] - 1) - couts[t] - abs(w[t]) * swap / 252
        lowr[t] = w[t] * (adv[t] / c[t - 1] - 1) - couts[t] - abs(w[t]) * swap / 252
        if signe[t] < 0: lowr[t] = w[t] * (adv[t] / c[t - 1] - 1) - couts[t] - abs(w[t]) * swap / 252
    return pd.DataFrame({'date_et': D.date_et, 'ret': ret, 'ret_low': lowr, 'w': w})
def sleeve_A(D, swap=0.05, taux_bp=6, ma='ma200', long_short=False):
    c = D.c.values.astype(float); ma = D[ma].values; vol = D.vol20.values
    cible = np.where(np.isfinite(ma) & np.isfinite(vol) & (vol > 0), np.minimum(1.0, 0.15 / np.where(vol > 0, vol, np.nan)), 0.0)
    signe = np.where(c > ma, 1.0, -1.0 if long_short else 0.0)
    cible = np.where(np.isfinite(cible), cible, 0.0) * np.where(np.isfinite(ma), signe, 0.0)
    w = np.zeros(len(c)); couts = np.zeros(len(c))
    for t in range(1, len(c)):
        w[t] = cible[t - 1]
        couts[t] = taux_bp / 10000 * abs(cible[t - 1] - (cible[t - 2] if t >= 2 else 0.0))
    return _finaliser(D, w, couts, swap)
def sleeve_C(D, swap=0.05, taux_bp=6, ma_c='ma50', ma_l='ma200'):
    c = D.c.values.astype(float)
    actif = (c > D[ma_c].values) & (D[ma_c].values > D[ma_l].values)
    cible = np.where(actif & np.isfinite(D.vol20.values) & (D.vol20.values > 0), np.minimum(1.0, 0.15 / D.vol20.values), 0.0)
    cible = np.where(np.isfinite(cible), cible, 0.0)
    w = np.zeros(len(c)); couts = np.zeros(len(c))
    for t in range(1, len(c)):
        w[t] = cible[t - 1]
        couts[t] = taux_bp / 10000 * abs(cible[t - 1] - (cible[t - 2] if t >= 2 else 0.0))
    return _finaliser(D, w, couts, swap)
def sleeve_B(D, swap=0.05, taux_bp=6, entree=55, sortie=20, k_stop=2.0):
    c = D.c.values.astype(float); h = D.h.values.astype(float); l = D.l.values.astype(float)
    hhE, llE = D[f'hh{entree}'].values, D[f'll{entree}'].values
    hhS, llS = D[f'hh{sortie}'].values, D[f'll{sortie}'].values
    w = np.zeros(len(c)); couts = np.zeros(len(c)); rets_spec = {}
    pos = 0; prix_stop = None; w_pos = 0.0
    for t in range(1, len(c)):
        # decisions prises a la cloture t-1, appliquees au jour t
        if pos == 0:
            if np.isfinite(hhE[t - 1]) and c[t - 1] > hhE[t - 1]: pos, w_pos = 1, min(1.0, 0.15 / D.vol20.iloc[t - 1]) if np.isfinite(D.vol20.iloc[t - 1]) and D.vol20.iloc[t - 1] > 0 else 0.0
            elif np.isfinite(llE[t - 1]) and c[t - 1] < llE[t - 1]: pos, w_pos = -1, min(1.0, 0.15 / D.vol20.iloc[t - 1]) if np.isfinite(D.vol20.iloc[t - 1]) and D.vol20.iloc[t - 1] > 0 else 0.0
            if pos != 0:
                prix_stop = c[t - 1] - pos * k_stop * D.atr20.iloc[t - 1]
                couts[t] += taux_bp / 10000 * w_pos
        w[t] = pos * w_pos
        if pos != 0:
            touche = (l[t] <= prix_stop) if pos > 0 else (h[t] >= prix_stop)
            sortie_tend = (c[t] < llS[t]) if pos > 0 else (c[t] > hhS[t])
            if touche:
                rets_spec[t] = (pos * w_pos * (prix_stop / c[t - 1] - 1), True)
                pos, w_pos = 0, 0.0; couts[t] += taux_bp / 10000 * abs(w[t])
            elif sortie_tend:
                # sortie effective demain: on marque la fin apres le jour t
                rets_spec[t] = (None, False)
                # fermera en t+1 via w[t+1]=0: gere ci-dessous
                pos = 0; w_pos = 0.0
                # le poids de demain sera nul; noter pour cout de sortie demain
                couts[t] += 0.0
                rets_spec[t] = (None, False)
                # memoriser cout sortie au lendemain
                if t + 1 < len(c): couts[t + 1] += taux_bp / 10000 * abs(w[t])
    S = _finaliser(D, w, couts, swap)
    for t, (val, is_stop) in rets_spec.items():
        if val is not None:
            S.loc[t, 'ret'] = val - couts[t] - abs(w[t]) * swap / 252
            S.loc[t, 'ret_low'] = val - couts[t] - abs(w[t]) * swap / 252
    return S
def episodes(S):
    """Episodes de position continue (w != 0): PnL compose."""
    out = []; en = False; acc = 1.0
    for r in S.itertuples():
        if r.w != 0 and np.isfinite(r.ret):
            acc *= (1 + r.ret); en = True
        elif en:
            out.append(acc - 1); acc = 1.0; en = False
    if en: out.append(acc - 1)
    return np.array(out)
def mesures_sleeve(S):
    S = S.dropna(subset=['ret']).reset_index(drop=True)
    if not len(S): return {'n_jours': 0}
    eq = (1 + S.ret).cumprod(); annees = (S.date_et.iloc[-1][:4])
    duree_ans = len(S) / 252
    tot = float(eq.iloc[-1] - 1)
    ep = episodes(S)
    gp = ep[ep > 0].sum(); gl = -ep[ep < 0].sum()
    par_annee = {}
    S2 = S.copy(); S2['annee'] = S2.date_et.str[:4]
    for a, g in S2.groupby('annee'): par_annee[a] = round(float((1 + g.ret).prod() - 1) * 100, 2)
    return {'n_jours': len(S), 'rendement_total_pct': round(tot * 100, 2),
            'cagr_pct': round(float(eq.iloc[-1] ** (1 / duree_ans) - 1) * 100, 2) if eq.iloc[-1] > 0 else None,
            'vol_pct': round(float(S.ret.std() * np.sqrt(252) * 100), 2),
            'dd_max_pct': round(float((eq / eq.cummax() - 1).min() * 100), 2),
            'pf_episodes': round(float(gp / gl), 3) if gl > 0 else None,
            'n_episodes': int(len(ep)), 'par_annee_pct': par_annee}
