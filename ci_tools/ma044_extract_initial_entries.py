#!/usr/bin/env python3
"""MA-044: labels de premiere entree depuis les paniers reels MA-043.
Aucune modification de MA-043: lecture seule de ses livrables."""
import pathlib
import pandas as pd

O = pathlib.Path('docs/checkpoints/MA_044'); O.mkdir(parents=True, exist_ok=True)
B = pd.read_csv('docs/checkpoints/MA_043/basket_reconstruction.csv', parse_dates=['open_first', 'close_last'])
T = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time', 'close_time'])
premier = {}
for tickets in B.tickets:
    t0 = int(str(tickets).split(';')[0]); premier[t0] = True
T0 = T[T.ticket.isin(premier)].set_index('ticket')
lignes = []
for _, b in B.iterrows():
    t0 = int(str(b.tickets).split(';')[0]); r = T0.loc[t0]
    lignes.append({'basket_id': b.basket_id, 'flow_id': b.flow_id, 'side': b.side,
                   'open_time_first_serveur': r.open_time, 'open_price_first': r.open_price,
                   'volume_first': r['size'], 'ticket_first': t0, 'n_positions_final': int(b.n_positions),
                   'basket_depth_class': 'shallow' if b.n_positions == 1 else ('medium' if b.n_positions <= 3 else 'deep'),
                   'final_basket_profit_usc': b.profit_net_usc, 'exit_edge_usd': b.edge_sortie_usd,
                   'close_time_last_serveur': b.close_last})
E = pd.DataFrame(lignes).sort_values('open_time_first_serveur')
E.to_csv(O / 'real_initial_entries.csv', index=False)
print(f"{len(E)} premieres entrees etiquetees"); print(E.basket_depth_class.value_counts().to_dict())
