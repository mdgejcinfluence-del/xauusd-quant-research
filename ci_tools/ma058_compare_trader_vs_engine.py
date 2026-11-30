#!/usr/bin/env python3
"""MA-058 etape 5: comparaison post-hoc (jamais pendant le replay).
Unite commune: USD de prix par unite de 0,01 lot. Trader:
edge_sortie_usd de MA-043 (ecart pondere sortie-entree, signe).
Moteur: pnl_par_unite du replay. Categories du mandat."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058')
B = pd.read_csv(O / 'trader003_baskets_normalized.csv', parse_dates=['open_first', 'close_last'])
R = pd.read_csv(O / 'forced_entry_replay_results.csv', parse_dates=['debut', 'fin'])
def categorie(t, e):
    if pd.isna(e): return 'NON_VERIFIABLE'
    if abs(t - e) <= 0.2 and t * e > 0: return 'BOTH_WIN_SIMILAR' if t > 0 else 'BOTH_LOSS_SIMILAR'
    if t > 0 and e < 0: return 'TRADER_WIN_ENGINE_LOSS'
    if t > 0 and e > 0: return 'TRADER_WIN_ENGINE_SMALLER_WIN' if e < t else 'TRADER_WIN_ENGINE_BIGGER_WIN'
    if t < 0 and e < 0: return 'TRADER_LOSS_ENGINE_SMALLER_LOSS' if e > t else 'TRADER_LOSS_ENGINE_BIGGER_LOSS'
    if t < 0 and e > 0: return 'TRADER_LOSS_ENGINE_WIN'
    return 'BOTH_WIN_SIMILAR' if t > 0 else 'BOTH_LOSS_SIMILAR'
lignes = []
for _, b in B.iterrows():
    ligne = {'basket_id': b.basket_id, 'flow_id': b.flow_id, 'side': b.side, 'entry_time': b.open_first,
             'trader_exit_time': b.close_last, 'trader_n_positions': b.n_positions,
             'trader_pnl_par_unite': round(float(b.edge_sortie_usd) * (1 if b.side == 'buy' else -1) * (1 if b.side == 'buy' else 1), 4),
             'trader_pnl_signe_usd_prix': None}
    # edge_sortie_usd MA-043 est deja signe dans le sens du trade (verifie MA-043: sortie - entree ponderee orientee)
    ligne['trader_pnl_par_unite'] = round(float(b.edge_sortie_usd) if b.side == 'buy' else -float(b.edge_sortie_usd), 4)
    for moteur in ('M0_no_management', 'M1_iroharo_like'):
        r = R[(R.basket_id == b.basket_id) & (R.moteur == moteur)]
        if not len(r): ligne[moteur + '_categorie'] = 'NON_VERIFIABLE'; continue
        r = r.iloc[0]; e = float(r.pnl_par_unite_usd_prix)
        ligne[moteur + '_pnl_par_unite'] = round(e, 4); ligne[moteur + '_exit_time'] = str(r.fin)
        ligne[moteur + '_motif'] = r.motif; ligne[moteur + '_profondeur'] = int(r.n_positions)
        ligne[moteur + '_duree_min'] = round(float(r.duree_min), 1); ligne[moteur + '_max_dd'] = round(float(r.max_floating_dd_usd), 3)
        ligne[moteur + '_categorie'] = categorie(ligne['trader_pnl_par_unite'], e)
        ligne[moteur + '_difference'] = round(e - ligne['trader_pnl_par_unite'], 4)
    lignes.append(ligne)
C = pd.DataFrame(lignes); C.to_csv(O / 'trader003_vs_engine_comparison.csv', index=False)
for m in ('M0_no_management', 'M1_iroharo_like'):
    print(m); print(C[m + '_categorie'].value_counts().to_dict())
    print('somme par unite trader:', round(C.trader_pnl_par_unite.sum(), 2), '| moteur:', round(C[m + '_pnl_par_unite'].sum(), 2))
