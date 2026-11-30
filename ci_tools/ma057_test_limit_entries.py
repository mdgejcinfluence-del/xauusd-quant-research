#!/usr/bin/env python3
"""Etape B: entrees limites (amelioration 0,25/0,50/0,80; fill <=180 s;
non rempli compte 0 dans l expectancy par signal)."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, metriques, PAYOFF_REF, O
G, E = charger(); M = Marche(G)
def executer(mode, imp=0.0):
    lignes = []
    for _, e in E.iterrows():
        s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
        if i + 1081 >= len(M.bid): continue
        periode = 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'; px0 = M.entree(i, s)
        rempli, ie, px = True, i, px0
        if mode == 'limite':
            cible = px0 - s * imp; rempli = False
            for j in range(i, i + 181):
                px_j = M.ask[j] if s > 0 else M.bid[j]
                if (s > 0 and px_j <= cible) or (s < 0 and px_j >= cible): rempli, ie, px = True, j, cible; break
        r = simuler_trade(M, ie, s, px, **PAYOFF_REF) if rempli else None
        lignes.append({'famille': e.famille, 'periode': periode, 'rempli': rempli,
                       'pnl': r[0] if r else 0.0, 'pnl_si_rempli': r[0] if r else np.nan})
    return pd.DataFrame(lignes)
sorties = []
for mode, imp in [('immediat', 0.0), ('limite', 0.25), ('limite', 0.50), ('limite', 0.80)]:
    D = executer(mode, imp)
    for (fam, per), d in D.groupby(['famille', 'periode']):
        m1 = metriques(d.rename(columns={'pnl_si_rempli': 'pnl'})[d.rempli].assign(pnl=d[d.rempli].pnl_si_rempli)) if d.rempli.any() else {}
        sorties.append({'construction': f'{mode}_{imp}', 'famille': fam, 'periode': per, 'signaux': len(d),
                        'fill_rate_pct': round(d.rempli.mean() * 100, 1),
                        'expectancy_par_signal': round(d.pnl.mean(), 4),
                        'expectancy_remplis': round(d.pnl_si_rempli.mean(), 4) if d.rempli.any() else None,
                        'pf_remplis': m1.get('profit_factor')})
R = pd.DataFrame(sorties); R.to_csv(O / 'limit_entry_results.csv', index=False); print(R.to_string())
