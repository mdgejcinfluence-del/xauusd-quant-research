#!/usr/bin/env python3
"""USTECH-FADE Moteur C (spec b46e7222). Signaux sur barres TF
(1h ou 15min) mid, execution sur barres 5min, flat 16h00 ET.
Aucun parametre optimisable: tout vient de la spec figee."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/USTECH')
FERIES_US_2025_26 = {'2025-09-01','2025-11-27','2025-12-25','2026-01-01','2026-01-19','2026-02-16','2026-04-03','2026-05-25','2026-06-19','2026-07-03'}
def charger():
    fichiers = sorted(glob.glob(str(O / 'BARS5_USATECH_*.csv.gz')))
    D = pd.concat([pd.read_csv(f, parse_dates=['ts']) for f in fichiers]).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    D['date_et'] = D.et.dt.date.astype(str); D['min_et'] = D.et.dt.hour * 60 + D.et.dt.minute
    return D
def tf_bars(D, regle):
    g = D.set_index('ts')
    B = pd.DataFrame({'o': g.o.resample(regle).first(), 'h': g.h.resample(regle).max(), 'l': g.l.resample(regle).min(),
                      'c': g.c.resample(regle).last(), 'vol': g.vol.resample(regle).sum()}).dropna().reset_index()
    B['et'] = B.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    B['date_et'] = B.et.dt.date.astype(str); B['min_et'] = B.et.dt.hour * 60 + B.et.dt.minute
    return B
def indicateurs(B):
    tr = pd.concat([B.h - B.l, (B.h - B.c.shift()).abs(), (B.l - B.c.shift()).abs()], axis=1).max(axis=1)
    B['atr14'] = tr.ewm(alpha=1/14, adjust=False).mean()
    B['atr5'] = tr.ewm(alpha=1/5, adjust=False).mean(); B['atr50'] = tr.ewm(alpha=1/50, adjust=False).mean()
    B['ema50'] = B.c.ewm(span=50, adjust=False).mean(); B['ema200'] = B.c.ewm(span=200, adjust=False).mean()
    B['vol_ma20'] = B.vol.rolling(20).mean()
    B['ratio_regime'] = B.atr5 / B.atr50
    # IB et prior par jour ET (sur barres TF du jour)
    B['ib_high'] = np.nan; B['ib_low'] = np.nan; B['prior_high'] = np.nan; B['prior_low'] = np.nan; B['vwap'] = np.nan
    for date, idx in B.groupby('date_et').groups.items():
        ii = sorted(idx); rth = [j for j in ii if 570 <= B.min_et.iloc[B.index.get_loc(j)] < 960] if False else None
    # (boucle vectorisee ci-dessous, plus simple et sure)
    B['rth'] = (B.min_et >= 570) & (B.min_et < 960)
    ib = B[B.rth & (B.min_et < 630)].groupby('date_et').agg(ib_high=('h', 'max'), ib_low=('l', 'min'))
    jour = B[B.rth].groupby('date_et').agg(j_high=('h', 'max'), j_low=('l', 'min'))
    prior = jour.shift(1).rename(columns={'j_high': 'prior_high', 'j_low': 'prior_low'})
    B = B.join(ib, on='date_et').join(prior, on='date_et')
    # VWAP session RTH cumule (prix typique x volume)
    B['tp'] = (B.h + B.l + B.c) / 3
    rth = B[B.rth]
    cum = rth.groupby('date_et').apply(lambda d: (d.tp * d.vol).cumsum() / d.vol.cumsum(), include_groups=False)
    B.loc[rth.index, 'vwap'] = np.array(cum).ravel() if len(cum) else np.nan
    return B
def signaux(B, W, vol_mult):
    """Retourne DataFrame des signaux (barre i de confirmation)."""
    out = []
    for i in range(max(W, 200) + 1, len(B) - 1):
        r = B.iloc[i]
        if not r.rth or not (630 <= r.min_et < 900): continue  # apres IB, entree possible avant 15h
        if pd.Timestamp(r.ts).tz_localize('UTC').tz_convert('America/New_York').strftime('%H:%M') >= '15:00': continue
        if not np.isfinite(r.atr14) or not np.isfinite(r.ema200) or not np.isfinite(r.ib_low): continue
        if r.ratio_regime > 2.0: continue
        hm = r.et.strftime('%H:%M')
        if ('08:20' <= hm <= '08:45') or ('13:50' <= hm <= '14:30'): continue
        cascade = (r.c - B.c.iloc[i - W]) 
        meche_bas = min(r.o, r.c) - r.l; meche_haut = r.h - max(r.o, r.c); amp = r.h - r.l
        # LONG
        if r.c < min(r.ib_low, r.prior_low) and cascade < -3 * r.atr14:
            epuis = (r.vol < vol_mult * r.vol_ma20) or (r.c > r.o and amp > 0 and meche_bas >= 0.5 * amp)
            if epuis and r.c > r.o and r.c > B.c.iloc[i - 1] and r.c > B.c.iloc[i - 3]:
                if not (r.c < r.ema200 and r.c <= r.ema50):
                    out.append({'i': i, 'side': 1, 'extreme': r.l, 'date_et': r.date_et})
                    continue
        # SHORT
        if r.c > max(r.ib_high, r.prior_high) and cascade > 3 * r.atr14:
            epuis = (r.vol < vol_mult * r.vol_ma20) or (r.c < r.o and amp > 0 and meche_haut >= 0.5 * amp)
            if epuis and r.c < r.o and r.c < B.c.iloc[i - 1] and r.c < B.c.iloc[i - 3]:
                if not (r.c > r.ema200 and r.c >= r.ema50):
                    out.append({'i': i, 'side': -1, 'extreme': r.h, 'date_et': r.date_et})
    return pd.DataFrame(out)
def executer(B, D5, sig, couts_bp=(3, 6, 9)):
    """Execution 5min jusqu'a 16h00 ET du meme jour. Retourne trades
    avec PnL en R pour chaque niveau de cout (cles R1x/R2x/R3x)."""
    B = B.reset_index(drop=True)
    trades = []; occupe_jusqua = -1; dernier = {}
    index5 = {t: j for j, t in enumerate(D5.ts)}
    for sg in sig.itertuples():
        i = int(sg.i); s = int(sg.side)
        if i <= occupe_jusqua: continue
        if dernier.get(s) is not None and i - dernier[s] < 10: continue
        entree_barre = B.iloc[i + 1]
        t0 = entree_barre.ts
        if t0 not in index5: continue
        j0 = index5[t0]; entree = float(D5.o.iloc[j0])
        atr = float(B.atr14.iloc[i])
        stop = min(float(sg.extreme), entree - 3 * atr) if s > 0 else max(float(sg.extreme), entree + 3 * atr)
        dist = abs(entree - stop)
        if dist <= 0: continue
        ib_h, ib_l, vwap = float(B.ib_high.iloc[i]), float(B.ib_low.iloc[i]), float(B.vwap.iloc[i])
        tl2 = ib_h if s > 0 else ib_l
        tl1 = vwap if (entree < vwap < tl2 if s > 0 else entree > vwap > tl2) else None
        jour = D5[D5.date_et == sg.date_et]; jour = jour[(jour.ts >= t0) & (jour.min_et < 960)]
        reste = 1.0; pnl_prix = 0.0; pire = 0.0; motif = 'FLAT16H'; sortie_t = jour.ts.iloc[-1] if len(jour) else t0
        for b in jour.itertuples():
            lo, hi = float(b.l), float(b.h)
            pire = min(pire, s * (lo - entree) if s > 0 else s * (hi - entree))
            stoppe = (lo <= stop) if s > 0 else (hi >= stop)
            if stoppe:
                pnl_prix += reste * s * (stop - entree); motif = 'STOP'; sortie_t = b.ts; reste = 0.0; break
            if tl1 is not None and reste == 1.0 and ((s > 0 and hi >= tl1) or (s < 0 and lo <= tl1)):
                pnl_prix += 0.5 * s * (tl1 - entree); reste = 0.5; tl1 = None
                if (s > 0 and hi >= tl2) or (s < 0 and lo <= tl2):
                    pnl_prix += reste * s * (tl2 - entree); motif = 'TL2'; sortie_t = b.ts; reste = 0.0; break
                continue
            if (s > 0 and hi >= tl2) or (s < 0 and lo <= tl2):
                pnl_prix += reste * s * (tl2 - entree); motif = 'TL2'; sortie_t = b.ts; reste = 0.0; break
        if reste > 0:
            pxf = float(jour.c.iloc[-1]) if len(jour) else entree
            pnl_prix += reste * s * (pxf - entree)
        tr = {'t_entree': t0, 't_sortie': sortie_t, 'side': s, 'entree': entree, 'stop_dist': dist,
              'pnl_prix': float(pnl_prix), 'pire_R': float(pire / dist), 'motif': motif,
              'regime_ratio': float(B.ratio_regime.iloc[i]), 'date_et': sg.date_et, 'heure_et': entree_barre.et.strftime('%H:%M')}
        for nom, bp in zip(('R1x', 'R2x', 'R3x'), couts_bp):
            tr[nom] = float((pnl_prix - bp / 10000 * entree) / dist)
        trades.append(tr); dernier[s] = i
        occupe_jusqua = i + 1 + int((pd.Timestamp(sortie_t) - pd.Timestamp(t0)).total_seconds() // (3600 if len(B) and (B.ts.iloc[1] - B.ts.iloc[0]).total_seconds() > 900 else 900))
    return pd.DataFrame(trades)
def metriques(T, col='R2x', risque=0.01):
    if not len(T): return {'n': 0}
    T = T.sort_values('t_entree').reset_index(drop=True)
    eqv = [100.0]; jour = None; perte_j = 0.0; bloque = False; arret_total = False; garde = []; consec = 0
    for r in T.itertuples():
        if arret_total: break
        j = r.date_et
        if j != jour: jour, perte_j, bloque = j, 0.0, False
        if bloque: continue
        taille = 0.5 if r.regime_ratio <= 1.0 else 1.0
        garde.append(r); eqv.append(eqv[-1] * (1 + getattr(r, col) * risque * taille))
        perte_j += min(0.0, getattr(r, col) * risque * taille * 100)
        consec = consec + 1 if getattr(r, col) < 0 else 0
        if perte_j <= -4.0 or consec >= 3: bloque = True
        if eqv[-1] <= 92.0: arret_total = True
    if not garde: return {'n': 0}
    R = pd.DataFrame(garde); eq = pd.Series(eqv)
    dd = float((eq / eq.cummax() - 1).min() * 100)
    gp = R[R[col] > 0][col].sum(); gl = -R[R[col] < 0][col].sum()
    return {'n': len(R), 'esperance_R': round(float(R[col].mean()), 4),
            'profit_factor': round(float(gp / gl), 3) if gl > 0 else float('inf'),
            'taux_reussite': round(float((R[col] > 0).mean() * 100), 1),
            'pire_trade_R': round(float(R[col].min()), 2), 'dd_pct': round(dd, 2), '_R': R}
