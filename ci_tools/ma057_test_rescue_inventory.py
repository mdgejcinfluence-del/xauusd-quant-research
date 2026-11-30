#!/usr/bin/env python3
"""Etape G: rescue leger (UN ajout apres -1,5 USD, sortie au prix
moyen +0,3, hard stop moyen -3,5, timeout 900 s) sur l entree
immediate des deux familles, compare au sans-rescue (reference).
Gate du mandat: le rescue n est un candidat que si une
transformation approche le break-even; ici il est mesure a titre
de diagnostic borne, queues comparees explicitement."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, PAYOFF_REF, O
G, E = charger(); M = Marche(G)
def avec_rescue(i, s, px):
    fin = min(len(M.bid) - 1, i + 900); sorties = M.bid[i:fin + 1] if s > 0 else M.ask[i:fin + 1]
    n, somme = 1, px; ajoute = False
    for k, p in enumerate(sorties):
        moy = somme / n; pnl_u = (p - moy) * s
        if not ajoute and k >= 60 and (p - px) * s <= -1.5:
            somme += M.entree(i + k, s); n += 1; ajoute = True; moy = somme / n; pnl_u = (p - moy) * s
        if pnl_u >= (1.2 if n == 1 else 0.3): return (p - moy) * s * n, 'TP_MOY' if n > 1 else 'TP'
        if pnl_u <= (-3.5 if n > 1 else -1.8): return (p - moy) * s * n, 'HARD' if n > 1 else 'SL'
    p = sorties[-1]; return (p - somme / n) * s * n, 'TIMEOUT'
lignes = []
for _, e in E.iterrows():
    s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
    if i + 1000 >= len(M.bid): continue
    per = 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'
    r0 = simuler_trade(M, i, s, M.entree(i, s), **PAYOFF_REF); r1 = avec_rescue(i, s, M.entree(i, s))
    lignes.append({'famille': e.famille, 'periode': per, 'sans_rescue': r0[0] if r0 else np.nan, 'avec_rescue': r1[0]})
D = pd.DataFrame(lignes).dropna(); sorties = []
for (fam, per), d in D.groupby(['famille', 'periode']):
    for col in ('sans_rescue', 'avec_rescue'):
        m = metriques(d.rename(columns={col: 'pnl'})); sorties.append({'variante': col, 'famille': fam, 'periode': per, **m})
R = pd.DataFrame(sorties); R.to_csv(O / 'rescue_results.csv', index=False); print(R.to_string())
