#!/usr/bin/env python3
"""USTECH-R123 (spec 0e051f43). Regles figees R1/R2/R3, execution
1min, couts 3/6/9bp. Aucun parametre reglable."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/USTECH')
def charger():
    fichiers = sorted(glob.glob(str(O / 'BARS1_USATECH_*.csv.gz')))
    D = pd.concat([pd.read_csv(f, parse_dates=['ts']) for f in fichiers]).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    D['date_et'] = D.et.dt.date.astype(str); D['min_et'] = D.et.dt.hour * 60 + D.et.dt.minute
    return D
def tf(D, regle):
    g = D.set_index('ts')
    B = pd.DataFrame({'o': g.o.resample(regle).first(), 'h': g.h.resample(regle).max(), 'l': g.l.resample(regle).min(),
                      'c': g.c.resample(regle).last(), 'vol': g.vol.resample(regle).sum()}).dropna().reset_index()
    B['et'] = B.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    B['date_et'] = B.et.dt.date.astype(str); B['min_et'] = B.et.dt.hour * 60 + B.et.dt.minute
    return B
def ajouter_indicateurs(B15, D):
    tr = pd.concat([B15.h - B15.l, (B15.h - B15.c.shift()).abs(), (B15.l - B15.c.shift()).abs()], axis=1).max(axis=1)
    B15['atr14'] = tr.ewm(alpha=1/14, adjust=False).mean()
    delta = B15.c.diff(); gain = delta.clip(lower=0).ewm(alpha=1/2, adjust=False).mean(); perte = (-delta.clip(upper=0)).ewm(alpha=1/2, adjust=False).mean()
    B15['rsi2'] = 100 - 100 / (1 + gain / perte.replace(0, np.nan))
    B15['rth'] = (B15.min_et >= 570) & (B15.min_et < 960)
    B15['tp'] = (B15.h + B15.l + B15.c) / 3
    B15['vwap'] = np.nan
    rth = B15[B15.rth]
    cum = rth.groupby('date_et').apply(lambda d: (d.tp * d.vol).cumsum() / d.vol.cumsum(), include_groups=False)
    B15.loc[rth.index, 'vwap'] = np.array(cum).ravel()
    return B15
def contexte_jour(D, B15):
    jour = D.groupby('date_et').c.last().rename('close_j')
    J = jour.to_frame(); J['ema50'] = J.close_j.ewm(span=50, adjust=False).mean(); J['ema200'] = J.close_j.ewm(span=200, adjust=False).mean()
    J = J.shift(1)  # dernier jour complet
    return J
def blocs_jour(D):
    return {d: g.reset_index(drop=True) for d, g in D.groupby('date_et')}
def executer(jour_bars, t_entree, side, stop, cible, duree_max_min=None):
    """jour_bars: barres 1min du jour ET. Entree a l'ouverture de la
    barre a t_entree. Sortie: stop d'abord si meme barre, cible,
    time-stop, ou flat 15h55 (ouverture barre 15h55)."""
    idx = jour_bars.index[jour_bars.ts == t_entree]
    if len(idx) == 0: return None
    j0 = int(idx[0]); entree = float(jour_bars.o.iloc[j0]); dist = abs(entree - stop)
    if dist <= 0: return None
    fin = jour_bars.index[jour_bars.min_et == 955]
    jfin = int(fin[0]) if len(fin) else len(jour_bars) - 1
    if duree_max_min is not None: jfin = min(jfin, j0 + duree_max_min)
    pnl = None; motif = 'FLAT1555'; t_sortie = jour_bars.ts.iloc[jfin]
    pire = 0.0
    for j in range(j0, jfin):
        b = jour_bars.iloc[j]
        pire = min(pire, side * ((float(b.l) if side > 0 else float(b.h)) - entree))
        touche_stop = float(b.l) <= stop if side > 0 else float(b.h) >= stop
        touche_cible = cible is not None and (float(b.h) >= cible if side > 0 else float(b.l) <= cible)
        if touche_stop:
            pnl = side * (stop - entree); motif = 'STOP'; t_sortie = b.ts; break
        if touche_cible:
            pnl = side * (cible - entree); motif = 'CIBLE'; t_sortie = b.ts; break
    if pnl is None:
        px = float(jour_bars.o.iloc[jfin]) if motif == 'FLAT1555' and jfin < len(jour_bars) else float(jour_bars.c.iloc[jfin - 1])
        pnl = side * (px - entree); motif = 'TIME' if duree_max_min is not None and jfin == j0 + duree_max_min else 'FLAT1555'
    tr = {'t_entree': t_entree, 't_sortie': t_sortie, 'side': side, 'entree': entree, 'stop_dist': dist, 'stop_prix': stop, 'cible_prix': cible,
          'pnl_prix': float(pnl), 'pire_R': float(pire / dist), 'motif': motif}
    for nom, bp in (('R1x', 3), ('R2x', 6), ('R3x', 9)):
        tr[nom] = float((pnl - bp / 10000 * entree) / dist)
    return tr
def NEWS(t):
    hm = t.strftime('%H:%M'); return ('08:20' <= hm <= '08:45') or ('13:50' <= hm <= '14:30')
def regle_R1(D, B5, J, blocs):
    trades = []
    B5 = B5.reset_index(drop=True)
    par_jour = {d: g for d, g in B5.groupby('date_et')}
    for date, g in par_jour.items():
        if date not in J.index or not np.isfinite(J.ema50.loc[date]): continue
        side = 1 if J.close_j.loc[date] > J.ema50.loc[date] else -1
        orng = g[(g.min_et >= 570) & (g.min_et < 600)]
        if len(orng) < 6: continue
        oh, ol = float(orng.h.max()), float(orng.l.min())
        apres = g[g.min_et >= 600]
        jb = blocs.get(date)
        if jb is None: continue
        for k in range(len(apres) - 1):
            b = apres.iloc[k]
            casse = float(b.c) > oh if side > 0 else float(b.c) < ol
            if not casse: continue
            t_ent = apres.iloc[k + 1].ts
            et_ent = apres.iloc[k + 1].et
            if NEWS(et_ent) or apres.iloc[k + 1].min_et >= 930: break
            stop = ol if side > 0 else oh
            entree_ref = float(apres.iloc[k + 1].o); dist = abs(entree_ref - stop)
            if dist <= 0: break
            cible = entree_ref + side * 1.5 * dist
            tr = executer(jb, t_ent, side, stop, cible)
            if tr: tr.update(regle='R1', date_et=date); trades.append(tr)
            break
    return pd.DataFrame(trades)
def regle_R2(D, B15, J, blocs):
    trades = []; occupe = None
    B15 = B15.reset_index(drop=True)
    for i in range(len(B15) - 1):
        r = B15.iloc[i]
        if not r.rth or r.min_et >= 915: continue
        if r.date_et not in J.index or not np.isfinite(J.ema200.loc[r.date_et]): continue
        if not (J.close_j.loc[r.date_et] > J.ema200.loc[r.date_et]): continue
        if not (np.isfinite(r.rsi2) and r.rsi2 < 10 and np.isfinite(r.vwap) and r.c > r.vwap - r.atr14): continue
        nxt = B15.iloc[i + 1]
        if nxt.date_et != r.date_et or nxt.min_et >= 930 or NEWS(nxt.et): continue
        entree_ref = float(nxt.o)
        if not (r.vwap > entree_ref): continue
        if occupe is not None and nxt.ts <= occupe: continue
        stop = entree_ref - 1.5 * float(r.atr14)
        jb = blocs.get(r.date_et)
        if jb is None: continue
        tr = executer(jb, nxt.ts, 1, stop, float(r.vwap), duree_max_min=120)
        if tr:
            tr.update(regle='R2', date_et=r.date_et); trades.append(tr); occupe = tr['t_sortie']
    return pd.DataFrame(trades)
def regle_R3(D, B15, J, blocs):
    trades = []
    B15i = B15.set_index('ts')
    for date, jb in blocs.items():
        matin = jb[(jb.min_et >= 570) & (jb.min_et <= 600)]
        if len(matin) < 30: continue
        r_matin = float(jb.o[jb.min_et == 600].iloc[0]) / float(matin.o.iloc[0]) - 1 if (jb.min_et == 600).any() else np.nan
        if not np.isfinite(r_matin) or abs(r_matin) <= 0.003: continue
        side = 1 if r_matin > 0 else -1
        barre1515 = B15[(B15.date_et == date) & (B15.min_et == 915)]
        if not len(barre1515): continue
        b = barre1515.iloc[0]
        if not np.isfinite(b.vwap) or not np.isfinite(b.atr14): continue
        if side > 0 and not (b.c > b.vwap): continue
        if side < 0 and not (b.c < b.vwap): continue
        t_ent = jb.ts[jb.min_et == 930]
        if not len(t_ent): continue
        t_ent = t_ent.iloc[0]
        entree_ref = float(jb.o[jb.min_et == 930].iloc[0])
        stop = entree_ref - side * float(b.atr14)
        tr = executer(jb, t_ent, side, stop, None)
        if tr: tr.update(regle='R3', date_et=date); trades.append(tr)
    return pd.DataFrame(trades)
def metriques(T, col='R2x'):
    if not len(T): return {'n': 0, 'esperance_R': None, 'profit_factor': None, 'taux_reussite': None, 'pire_trade_R': None, 'dd_05': None, 'dd_1': None}
    R = T[col]
    gp = R[R > 0].sum(); gl = -R[R < 0].sum()
    out = {'n': int(len(T)), 'esperance_R': round(float(R.mean()), 4),
           'profit_factor': round(float(gp / gl), 3) if gl > 0 else None,
           'taux_reussite': round(float((R > 0).mean() * 100), 1), 'pire_trade_R': round(float(R.min()), 2)}
    for nom, risque in (('dd_05', 0.005), ('dd_1', 0.01)):
        eq = (1 + R * risque).cumprod(); out[nom] = round(float((eq / eq.cummax() - 1).min() * 100), 2)
    return out

def blocs_arrays(D):
    out = {}
    for d, g in D.groupby('date_et'):
        g = g.reset_index(drop=True)
        out[d] = {'ts': g.ts.values, 'min_et': g.min_et.values, 'o': g.o.values.astype(float), 'h': g.h.values.astype(float),
                  'l': g.l.values.astype(float), 'c': g.c.values.astype(float)}
    return out
def executer_np(A, min_entree, side, stop_dist, cible_dist, flat_min=955, duree_max_min=None):
    pos = np.where(A['min_et'] == min_entree)[0]
    if len(pos) == 0: return None
    j0 = int(pos[0]); entree = float(A['o'][j0])
    stop = entree - side * stop_dist
    cible = entree + side * cible_dist if cible_dist is not None else None
    posf = np.where(A['min_et'] == flat_min)[0]
    jfin = int(posf[0]) if len(posf) else len(A['o']) - 1
    if duree_max_min is not None: jfin = min(jfin, j0 + duree_max_min)
    if jfin <= j0: return None
    h, l = A['h'][j0:jfin], A['l'][j0:jfin]
    touche_stop = (l <= stop) if side > 0 else (h >= stop)
    i_stop = int(np.argmax(touche_stop)) if touche_stop.any() else None
    i_cib = None
    if cible is not None:
        touche_c = (h >= cible) if side > 0 else (l <= cible)
        i_cib = int(np.argmax(touche_c)) if touche_c.any() else None
    if i_stop is not None and (i_cib is None or i_stop <= i_cib): pnl = side * (stop - entree)
    elif i_cib is not None: pnl = side * (cible - entree)
    else: pnl = side * (float(A['o'][jfin]) - entree)
    return float((pnl - 6 / 10000 * entree) / stop_dist)
