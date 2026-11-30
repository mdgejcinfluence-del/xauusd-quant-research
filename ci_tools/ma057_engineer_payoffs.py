#!/usr/bin/env python3
"""Etape E: structures de payoff bornees sur entree immediate
(TP/SL issus des distributions de l atlas, pas d optimisation libre)
+ stress slippage 0,05 sur la structure de reference."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, O
G, E = charger(); M = Marche(G)
STRUCTURES = {'ref_1.2_1.8_t900': dict(tp=1.2, sl=1.8, timeout=900), 'rr1_1.2_1.2_t900': dict(tp=1.2, sl=1.2, timeout=900),
              'fav_1.8_1.2_t900': dict(tp=1.8, sl=1.2, timeout=900), 'serre_0.8_1.8_t300': dict(tp=0.8, sl=1.8, timeout=300)}
sorties = []
for nom, st in STRUCTURES.items():
    for slip in ([0.0, 0.05] if nom == 'ref_1.2_1.8_t900' else [0.0]):
        lignes = []
        for _, e in E.iterrows():
            s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
            if i + 1000 >= len(M.bid): continue
            r = simuler_trade(M, i, s, M.entree(i, s), slip=slip, **st)
            lignes.append({'famille': e.famille, 'periode': 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid', 'pnl': r[0] if r else np.nan})
        D = pd.DataFrame(lignes).dropna()
        for (fam, per), d in D.groupby(['famille', 'periode']):
            sorties.append({'structure': nom, 'slippage': slip, 'famille': fam, 'periode': per, **metriques(d)})
R = pd.DataFrame(sorties); R.to_csv(O / 'payoff_structure_results.csv', index=False); print(R.to_string())
