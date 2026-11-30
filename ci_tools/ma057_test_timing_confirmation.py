#!/usr/bin/env python3
"""Etape C: delais 30/120 s et confirmation +0,25 USD <= 120 s."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, PAYOFF_REF, O
G, E = charger(); M = Marche(G)
def executer(mode):
    lignes = []
    for _, e in E.iterrows():
        s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
        if i + 1200 >= len(M.bid): continue
        periode = 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'; ie = i
        if mode.startswith('delai'): ie = i + int(mode.split('_')[1])
        elif mode == 'confirmation':
            base = M.sortie(i, s); ie = None
            for j in range(i, i + 121):
                if (M.sortie(j, s) - base) * s >= 0.25: ie = j; break
            if ie is None: lignes.append({'famille': e.famille, 'periode': periode, 'pnl': 0.0, 'rempli': False}); continue
        r = simuler_trade(M, ie, s, M.entree(ie, s), **PAYOFF_REF)
        lignes.append({'famille': e.famille, 'periode': periode, 'pnl': r[0] if r else 0.0, 'rempli': r is not None})
    return pd.DataFrame(lignes)
sorties = []
for mode in ['delai_30', 'delai_120', 'confirmation']:
    D = executer(mode)
    for (fam, per), d in D.groupby(['famille', 'periode']):
        dr = d[d.rempli]
        sorties.append({'construction': mode, 'famille': fam, 'periode': per, 'signaux': len(d), 'fill_rate_pct': round(d.rempli.mean() * 100, 1),
                        'expectancy_par_signal': round(d.pnl.mean(), 4), **{('pf_' + k): v for k, v in metriques(dr).items() if k == 'profit_factor'}})
R = pd.DataFrame(sorties); R.to_csv(O / 'timing_confirmation_results.csv', index=False); print(R.to_string())
