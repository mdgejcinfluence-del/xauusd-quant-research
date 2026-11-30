#!/usr/bin/env python3
"""MA-051: etiquetage des evenements (entree executable, sorties
TP/SL/timeout, MFE/MAE). Grille bornee du mandat; aucune optimisation ici."""
import pathlib
import numpy as np, pandas as pd
TMP = pathlib.Path('/tmp/ma050')
def etiqueter(G, E, tp, sl, timeout_min, glissement=0.0):
    bid = G.bid.to_numpy(); ask = G.ask.to_numpy(); idx = G.index
    pos = {t: i for i, t in enumerate(idx)}
    lignes = []
    for _, e in E.iterrows():
        i0 = pos.get(e.time)
        if i0 is None or i0 + 60 > len(G): continue
        s = 1 if e.side == 'buy' else -1
        entree = (ask[i0] + glissement) if s > 0 else (bid[i0] - glissement)
        fin = min(i0 + timeout_min * 60, len(G) - 1); sortie = None; motif = 'TIMEOUT'
        px_exec = bid if s > 0 else ask
        for j in range(i0 + 1, fin + 1):
            gain = s * (px_exec[j] - entree)
            if gain >= tp: sortie, motif = px_exec[j], 'TP'; break
            if gain <= -sl: sortie, motif = px_exec[j], 'SL'; break
        if sortie is None: sortie = px_exec[fin]
        pnl = s * (sortie - entree) - (glissement if motif != 'TIMEOUT' else 0)
        lignes.append({'time': e.time, 'side': e.side, 'famille': e.famille, 'pnl_usd': pnl, 'motif': motif,
                       'periode': 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'})
    return pd.DataFrame(lignes)
def metriques(P):
    if not len(P): return {'trades': 0}
    g = P[P.pnl_usd > 0].pnl_usd.sum(); p = -P[P.pnl_usd < 0].pnl_usd.sum()
    par_jour = P.assign(jour=P.time.dt.date).groupby('jour').pnl_usd.sum()
    return {'trades': int(len(P)), 'net_usd': round(float(P.pnl_usd.sum()), 2),
            'profit_factor': round(float(g / p), 3) if p > 0 else None, 'expectancy': round(float(P.pnl_usd.mean()), 3),
            'win_rate_pct': round(float((P.pnl_usd > 0).mean() * 100), 1),
            'concentration_jour_max_pct': round(float(par_jour.max() / g * 100), 1) if g > 0 else None}
if __name__ == '__main__':
    print('module d etiquetage pret')
