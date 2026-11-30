#!/usr/bin/env python3
"""Etape F: filtres no-trade simples (pre-signal uniquement) sur
l entree immediate, contre acceptation aleatoire meme frequence."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, PAYOFF_REF, O
G, E = charger(); M = Marche(G)
mid = pd.Series(M.mid, index=M.idx); range15 = (mid.rolling(900).max() - mid.rolling(900).min())
lignes = []
for _, e in E.iterrows():
    s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
    if i + 1000 >= len(M.bid): continue
    r = simuler_trade(M, i, s, M.entree(i, s), **PAYOFF_REF)
    lignes.append({'famille': e.famille, 'periode': 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid', 'pnl': r[0] if r else np.nan,
                   'spread': M.spread[i], 'range15': float(range15.iloc[i]) if i < len(range15) else np.nan})
D = pd.DataFrame(lignes).dropna()
med_range_dev = D[D.periode == 'dev'].range15.median()
FILTRES = {'tous': lambda d: d, 'spread<=0.36': lambda d: d[d.spread <= 0.36],
           'range15>=mediane_dev': lambda d: d[d.range15 >= med_range_dev],
           'spread_et_range': lambda d: d[(d.spread <= 0.36) & (d.range15 >= med_range_dev)]}
sorties = []
for nom, f in FILTRES.items():
    for (fam, per), d in D.groupby(['famille', 'periode']):
        a = f(d); sorties.append({'filtre': nom, 'famille': fam, 'periode': per, 'acceptation_pct': round(len(a) / len(d) * 100, 1), **metriques(a)})
rng = np.random.default_rng(3)
taux = {k: (len(f(D)) / len(D)) for k, f in FILTRES.items() if k != 'tous'}
for (fam, per), d in D.groupby(['famille', 'periode']):
    vals = [metriques(d[rng.random(len(d)) < taux['spread_et_range']]) for _ in range(10)]
    sorties.append({'filtre': 'random_meme_freq', 'famille': fam, 'periode': per, 'acceptation_pct': round(taux['spread_et_range'] * 100, 1),
                    'trades': int(np.mean([v['trades'] for v in vals])), 'expectancy': round(float(np.mean([v['expectancy'] for v in vals])), 4),
                    'profit_factor': round(float(np.mean([v['profit_factor'] for v in vals if v['profit_factor']])), 3)})
R = pd.DataFrame(sorties); R.to_csv(O / 'no_trade_filter_results.csv', index=False); print(R.to_string())
