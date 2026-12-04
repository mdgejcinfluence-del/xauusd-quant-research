#!/usr/bin/env python3
"""PROPFIRM-114 moteur (spec 770471d8). Series de sleeves MA200
(inchangee), portefeuilles, simulateur challenge 84j."""
import glob, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE')
D1D = O / 'D1'
L_LEV = 2.0
def charger_D1(instr):
    fichiers = sorted(glob.glob(str(D1D / f'D1_{instr}_*.csv')))
    if not fichiers: return None
    D = pd.concat([pd.read_csv(f) for f in fichiers]).drop_duplicates('date_et').sort_values('date_et').reset_index(drop=True)
    D = D[(D.vol_rth > 0) & (D.amp_rth > 0) & (D.date_et <= '2026-08-31')].reset_index(drop=True)  # jours reels, periode figee -> 2026-08-31
    return D
def sleeve(D, vol_cible, taux_bp, swap, L_ma=200, poids_permutes=None):
    """Retourne DataFrame date_et, ret, ret_low (rendements de la
    sleeve pour le jour t, poids decide a la cloture t-1)."""
    c = D.c.values.astype(float); low = D.l.values.astype(float)
    logr = np.full(len(c), np.nan); logr[1:] = np.log(c[1:] / c[:-1])
    cs = pd.Series(c); lr = pd.Series(logr)
    ma = cs.rolling(L_ma).mean().values
    vol20 = (lr.rolling(20).std() * np.sqrt(252)).values
    cible = np.where(np.isfinite(ma) & np.isfinite(vol20) & (c > ma), np.minimum(L_LEV, vol_cible / np.where(vol20 > 0, vol20, np.nan)), 0.0)
    cible = np.where(np.isfinite(cible), cible, 0.0)
    if poids_permutes is not None:
        cible = poids_permutes
    w = 0.0; rets = np.full(len(c), np.nan); lows = np.full(len(c), np.nan)
    for t in range(len(c) - 1):
        cout = 0.0
        if poids_permutes is None and abs(cible[t] - w) >= 0.10:
            cout = taux_bp / 10000 * abs(cible[t] - w); w = float(cible[t])
        elif poids_permutes is not None:
            w = float(cible[t])
        drag = w * swap / 252
        rets[t + 1] = w * (c[t + 1] / c[t] - 1) - cout - drag
        lows[t + 1] = w * (low[t + 1] / c[t] - 1) - cout - drag
    return pd.DataFrame({'date_et': D.date_et, 'ret': rets, 'ret_low': lows})
def buyhold(D, swap):
    c = D.c.values.astype(float); low = D.l.values.astype(float)
    rets = np.full(len(c), np.nan); lows = np.full(len(c), np.nan)
    rets[1:] = (c[1:] / c[:-1] - 1) - swap / 252
    lows[1:] = (low[1:] / c[:-1] - 1) - swap / 252
    return pd.DataFrame({'date_et': D.date_et, 'ret': rets, 'ret_low': lows})
def portefeuille(series_par_instr):
    R = None; Lw = None
    for instr, S in series_par_instr.items():
        r = S.set_index('date_et')['ret'].rename(instr); l = S.set_index('date_et')['ret_low'].rename(instr)
        R = r.to_frame() if R is None else R.join(r, how='outer')
        Lw = l.to_frame() if Lw is None else Lw.join(l, how='outer')
    return pd.DataFrame({'date_et': R.index, 'ret': R.mean(axis=1).values, 'ret_low': Lw.mean(axis=1).values}).dropna().reset_index(drop=True)
def simuler_fenetres(ret, low, mode_dd='statique', horizon=84):
    n = len(ret); issues = {'reussite': 0, 'echec_dd': 0, 'echec_jour': 0, 'delai': 0}; durees = []
    for s in range(0, n - horizon + 1):
        eq = 100.0; pic = 100.0; issue = 'delai'; duree = horizon
        for k in range(horizon):
            eq_low = eq * (1 + low[s + k])
            if eq_low <= eq * 0.96:
                issue = 'echec_jour'; duree = k + 1; break
            if mode_dd == 'statique' and eq_low <= 92.0:
                issue = 'echec_dd'; duree = k + 1; break
            if mode_dd == 'trailing' and eq_low <= 0.92 * pic:
                issue = 'echec_dd'; duree = k + 1; break
            eq = eq * (1 + ret[s + k]); pic = max(pic, eq)
            if eq >= 115.0:
                issue = 'reussite'; duree = k + 1; break
        issues[issue] += 1
        if issue != 'delai': durees.append(duree)
    tot = sum(issues.values())
    return {'fenetres': tot, **{k: round(v / tot * 100, 2) for k, v in issues.items()},
            'duree_mediane_j': float(np.median(durees)) if durees else None}
def simuler_bootstrap(ret, low, mode_dd='statique', horizon=84, n_tirages=5000, graine=20260901, bloc=10):
    rng = np.random.default_rng(graine)
    n = len(ret); issues = {'reussite': 0, 'echec_dd': 0, 'echec_jour': 0, 'delai': 0}; durees = []
    nb = int(np.ceil(horizon / bloc))
    for _ in range(n_tirages):
        starts = rng.integers(0, n - bloc + 1, size=nb)
        idx = np.concatenate([np.arange(s0, s0 + bloc) for s0 in starts])[:horizon]
        eq = 100.0; pic = 100.0; issue = 'delai'; duree = horizon
        for k, j in enumerate(idx):
            eq_low = eq * (1 + low[j])
            if eq_low <= eq * 0.96:
                issue = 'echec_jour'; duree = k + 1; break
            if mode_dd == 'statique' and eq_low <= 92.0:
                issue = 'echec_dd'; duree = k + 1; break
            if mode_dd == 'trailing' and eq_low <= 0.92 * pic:
                issue = 'echec_dd'; duree = k + 1; break
            eq = eq * (1 + ret[j]); pic = max(pic, eq)
            if eq >= 115.0:
                issue = 'reussite'; duree = k + 1; break
        issues[issue] += 1
        if issue != 'delai': durees.append(duree)
    tot = sum(issues.values())
    return {'tirages': tot, **{k: round(v / tot * 100, 2) for k, v in issues.items()},
            'duree_mediane_j': float(np.median(durees)) if durees else None}
