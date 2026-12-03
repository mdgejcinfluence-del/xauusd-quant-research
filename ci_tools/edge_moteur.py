#!/usr/bin/env python3
"""EDGE-STATISTIQUE: familles F1-F4 sur barres M1 bid/ask agregees.
Segments (amendement a3812a26): apprentissage < 2024-10-20;
validation < 2025-09-26; TEST >= 2025-09-26 VERROUILLE dans le
code (refus sans survivants geles). Frais: spread deja dans les
prix + frais doubles ajoutes (spread d'entree re-ajoute +
slippage x2 aller-retour). Resultats en R (PnL/distance stop);
equity risque 1%/trade; coupe-circuit journalier -4%."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE')
SLIP = {'XAUUSD': 0.05, 'EURUSD': 0.00005, 'USDJPY': 0.005}
BORNES = {'apprentissage': ('2022-01-01', '2024-10-20'), 'validation': ('2024-10-20', '2025-09-26'), 'test': ('2025-09-26', '2026-09-01')}
def charger(paire):
    fichiers = sorted(glob.glob(str(O / 'bars' / f'BARS_{paire}_*.csv.gz')))
    if not fichiers: raise SystemExit(f'aucune barre pour {paire}')
    D = pd.concat([pd.read_csv(f, parse_dates=['ts']) for f in fichiers]).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    D['mid_c'] = (D.bid_c + D.ask_c) / 2
    return D
def tf_bars(D, regle):
    g = D.set_index('ts')
    B = pd.DataFrame({'o': g.mid_c.resample(regle).first(), 'h': g.mid_c.resample(regle).max(), 'l': g.mid_c.resample(regle).min(), 'c': g.mid_c.resample(regle).last(),
                      'bid_o': g.bid_c.resample(regle).first(), 'bid_h': g.bid_c.resample(regle).max(), 'bid_l': g.bid_c.resample(regle).min(), 'bid_c': g.bid_c.resample(regle).last(),
                      'ask_o': g.ask_c.resample(regle).first(), 'ask_h': g.ask_c.resample(regle).max(), 'ask_l': g.ask_c.resample(regle).min(), 'ask_c': g.ask_c.resample(regle).last(),
                      'spread': (g.ask_c - g.bid_c).resample(regle).median()}).dropna().reset_index()
    return B
def atr(B, n=14):
    tr = pd.concat([B.h - B.l, (B.h - B.c.shift()).abs(), (B.l - B.c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/n, adjust=False).mean()
def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))
def simuler(B, i_sig, s, stop_dist, duree_max, sortie_fn, paire):
    """Entree barre i_sig+1 a l'ouverture executable; stop intrabarre
    prioritaire; sortie_fn(i, ctx) -> prix de sortie signe ou None."""
    if i_sig + 1 >= len(B) or not np.isfinite(stop_dist) or stop_dist <= 0: return None
    i0 = i_sig + 1
    entree = B.ask_o.iloc[i0] if s > 0 else B.bid_o.iloc[i0]
    ctx = {'stop': entree - s * stop_dist, 'entree': entree, 'i0': i0}
    cout = float(B.spread.iloc[i_sig]) + 4 * SLIP[paire]
    i = i0
    while i < len(B) and i - i0 <= duree_max:
        lo = B.bid_l.iloc[i] if s > 0 else B.ask_l.iloc[i]
        hi = B.bid_h.iloc[i] if s > 0 else B.ask_h.iloc[i]
        if s > 0 and lo <= ctx['stop']: return _res(B, i0, i, s, entree, ctx['stop'], stop_dist, cout, 'STOP')
        if s < 0 and hi >= ctx['stop']: return _res(B, i0, i, s, entree, ctx['stop'], stop_dist, cout, 'STOP')
        px = sortie_fn(i, s, ctx, B)
        if px is not None: return _res(B, i0, i, s, entree, px, stop_dist, cout, 'REGLE')
        i += 1
    if i >= len(B): i = len(B) - 1
    px = B.bid_c.iloc[i] if s > 0 else B.ask_c.iloc[i]
    return _res(B, i0, i, s, entree, px, stop_dist, cout, 'FIN')
def _res(B, i0, i, s, entree, px_sortie, stop_dist, cout, motif):
    pnl = s * (px_sortie - entree) - cout
    return {'t_entree': B.ts.iloc[i0], 't_sortie': B.ts.iloc[i], 'side': int(s), 'stop_dist': float(stop_dist),
            'pnl_net': float(pnl), 'R': float(pnl / stop_dist), 'motif': motif}
def metriques(trades):
    if not trades: return {'n': 0}
    T = pd.DataFrame(trades).sort_values('t_entree').reset_index(drop=True)
    eqv = [100.0]; jour = None; perte_jour = 0.0; bloque = False; garde = []
    for r in T.itertuples():
        j = pd.Timestamp(r.t_entree).date()
        if j != jour: jour, perte_jour, bloque = j, 0.0, False
        if bloque: continue
        garde.append(r); eqv.append(eqv[-1] * (1 + r.R * 0.01)); perte_jour += min(0.0, r.R)
        if perte_jour <= -4.0: bloque = True
    if not garde: return {'n': 0}
    R = pd.DataFrame(garde); eq = pd.Series(eqv)
    dd = float((eq / eq.cummax() - 1).min() * 100)
    gp = R[R.pnl_net > 0].pnl_net.sum(); gl = -R[R.pnl_net < 0].pnl_net.sum()
    mois = R.set_index('t_entree').resample('ME').R.sum()
    return {'n': len(R), 'esperance_R': round(float(R.R.mean()), 4),
            'profit_factor': round(float(gp / gl), 3) if gl > 0 else float('inf'),
            'taux_reussite': round(float((R.R > 0).mean()), 3), 'dd_pct_risque1': round(dd, 2),
            'mois_positifs_pct': round(float((mois > 0).mean() * 100), 1) if len(mois) else 0.0, 'n_mois': len(mois), '_T': R}
def segmenter(T, segment):
    d0, d1 = BORNES[segment]
    return [t for t in T if d0 <= str(pd.Timestamp(t['t_entree']).date()) < d1]
# ---------------- F1 tendance cassure Donchian + trailing ----------------
def f1(D, paire, tf, N, k):
    B = tf_bars(D, '4h' if tf == 'H4' else '1D'); A = atr(B)
    haut = B.h.shift(1).rolling(N).max(); bas = B.l.shift(1).rolling(N).min()
    duree = 24 * 30 // (4 if tf == 'H4' else 24)
    trades = []; i = N + 15
    while i < len(B) - 1:
        s = 0
        if B.c.iloc[i] > haut.iloc[i]: s = 1
        elif B.c.iloc[i] < bas.iloc[i]: s = -1
        if s and np.isfinite(A.iloc[i]):
            etat = {}
            def sortie(j, s_, ctx, BB, A=A, k=k, etat=etat):
                # trailing sur clotures precedentes
                if j > ctx['i0']:
                    cand = BB.c.iloc[j - 1] - s_ * k * A.iloc[j - 1]
                    ctx['stop'] = max(ctx['stop'], cand) if s_ > 0 else min(ctx['stop'], cand)
                return None
            t = simuler(B, i, s, k * A.iloc[i], duree, sortie, paire)
            if t: trades.append(t); i = int((B.ts <= t['t_sortie']).sum()) - 1
        i += 1
    return trades
# ---------------- F2 retour a la moyenne ----------------
def f2(D, paire, mode, seuil, sortie_nom, k):
    B = tf_bars(D, '1h'); A = atr(B); R_ = rsi(B.c); sma = B.c.rolling(20).mean()
    trades = []; i = 30
    while i < len(B) - 1:
        s = 0
        if mode == 'RSI':
            bas_s, haut_s = seuil, 100 - seuil
            if R_.iloc[i - 1] >= bas_s and R_.iloc[i] < bas_s: s = 1
            elif R_.iloc[i - 1] <= haut_s and R_.iloc[i] > haut_s: s = -1
        else:  # Bollinger (20, 2)
            m, sd = sma.iloc[i], B.c.rolling(20).std().iloc[i]
            if np.isfinite(sd) and sd > 0:
                if B.c.iloc[i] < m - 2 * sd: s = 1
                elif B.c.iloc[i] > m + 2 * sd: s = -1
        if s and np.isfinite(A.iloc[i]):
            def sortie(j, s_, ctx, BB, R_=R_, sma=sma, sortie_nom=sortie_nom):
                if sortie_nom == 'SMA20':
                    if (s_ > 0 and BB.c.iloc[j] >= sma.iloc[j]) or (s_ < 0 and BB.c.iloc[j] <= sma.iloc[j]):
                        return BB.bid_c.iloc[j] if s_ > 0 else BB.ask_c.iloc[j]
                else:
                    if (s_ > 0 and R_.iloc[j] >= 50) or (s_ < 0 and R_.iloc[j] <= 50):
                        return BB.bid_c.iloc[j] if s_ > 0 else BB.ask_c.iloc[j]
                return None
            t = simuler(B, i, s, k * A.iloc[i], 24 * 5, sortie, paire)
            if t: trades.append(t); i = int((B.ts <= t['t_sortie']).sum()) - 1
        i += 1
    return trades
# ---------------- F3 momentum de session / F4 saisonnalite ----------------
def f34(D, paire, famille, param, biais=None):
    B = tf_bars(D, '1h'); A = atr(B)
    trades = []; i = 30
    while i < len(B) - 1:
        t_ = B.ts.iloc[i + 1]  # barre d'entree = suivante
        s = 0; duree = param['H']; k = param.get('k', 2.0)
        if famille == 'F3':
            if t_.hour == param['heure']:
                ref = i - param['ref_bars']
                if ref >= 0:
                    mv = B.c.iloc[i] - B.c.iloc[ref]
                    s = 1 if mv > 0 else (-1 if mv < 0 else 0)
        else:
            if t_.hour == param['heure'] and biais is not None:
                s = biais.get(param['heure'], 0)
        if s and np.isfinite(A.iloc[i]):
            def sortie(j, s_, ctx, BB, i0ref=None, duree=duree):
                if j - ctx['i0'] >= duree: return BB.bid_o.iloc[j] if s_ > 0 else BB.ask_o.iloc[j]
                return None
            t = simuler(B, i, s, k * A.iloc[i], duree + 2, sortie, paire)
            if t: trades.append(t); i = int((B.ts <= t['t_sortie']).sum()) - 1
        i += 1
    return trades
def biais_horaires(D, heures):
    B = tf_bars(D, '1h'); B = B[B.ts < BORNES['apprentissage'][1]]
    out = {}
    rets = B.c.diff()
    for h in heures:
        r = rets[B.ts.dt.hour == h]
        out[h] = 1 if r.mean() > 0 else -1
    return out
