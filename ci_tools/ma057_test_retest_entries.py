#!/usr/bin/env python3
"""Etape D: retest — pullback adverse 0,50 puis reprise favorable
0,25 depuis l extreme, attente <= 180 s, sinon no-trade."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, PAYOFF_REF, O
G, E = charger(); M = Marche(G)
lignes = []
for _, e in E.iterrows():
    s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
    if i + 1200 >= len(M.bid): continue
    periode = 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'; base = M.sortie(i, s)
    extreme, ie = base, None; pb = False
    for j in range(i, i + 181):
        p = M.sortie(j, s); extreme = min(extreme, p) if s > 0 else max(extreme, p)
        if (base - p) * s >= 0.50: pb = True
        if pb and (p - extreme) * s >= 0.25: ie = j; break
    r = simuler_trade(M, ie, s, M.entree(ie, s), **PAYOFF_REF) if ie is not None else None
    lignes.append({'famille': e.famille, 'periode': periode, 'pnl': r[0] if r else 0.0, 'rempli': r is not None})
D = pd.DataFrame(lignes); sorties = []
for (fam, per), d in D.groupby(['famille', 'periode']):
    dr = d[d.rempli]
    sorties.append({'construction': 'retest', 'famille': fam, 'periode': per, 'signaux': len(d), 'fill_rate_pct': round(d.rempli.mean() * 100, 1),
                    'expectancy_par_signal': round(d.pnl.mean(), 4), 'pf_remplis': metriques(dr).get('profit_factor')})
R = pd.DataFrame(sorties); R.to_csv(O / 'retest_entry_results.csv', index=False); print(R.to_string())
