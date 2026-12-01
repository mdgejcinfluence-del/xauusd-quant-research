#!/usr/bin/env python3
"""MA-059: labels seed (premiere entree de panier) et add
(renforcements historiques), strictement separes."""
import pathlib
import pandas as pd
O58 = pathlib.Path('docs/checkpoints/MA_058'); O = pathlib.Path('docs/checkpoints/MA_059'); O.mkdir(parents=True, exist_ok=True)
B = pd.read_csv(O58 / 'trader003_baskets_normalized.csv')
N = pd.read_csv(O58 / 'trader003_entries_normalized.csv', parse_dates=['open_time'])
seeds, adds = [], []
for _, b in B.iterrows():
    tickets = [int(x) for x in str(b.tickets).split(';')]
    P = N[N.trader_position_id.isin(tickets)].sort_values('open_time')
    for k, (_, p) in enumerate(P.iterrows()):
        ligne = {'basket_id': b.basket_id, 'position_id': int(p.trader_position_id), 'side': p.side,
                 'entry_time': p.open_time, 'entry_price': p.open_price, 'flow_id': b.flow_id,
                 'source_account_type': 'copieur (suiveur)'}
        if k == 0: ligne['first_position_id'] = int(p.trader_position_id); seeds.append(ligne)
        else:
            prev = P.iloc[k - 1]
            ligne.update({'add_index': k, 'distance_from_previous_entry': round(abs(p.open_price - prev.open_price), 3),
                          'time_from_previous_entry_min': round((p.open_time - prev.open_time).total_seconds() / 60, 2),
                          'current_basket_depth': k + 1}); adds.append(ligne)
S = pd.DataFrame(seeds); A = pd.DataFrame(adds)
S.to_csv(O / 'trader003_seed_entry_labels.csv', index=False); A.to_csv(O / 'trader003_add_entry_labels.csv', index=False)
print('seeds:', len(S), '| adds historiques:', len(A), '| total positions:', len(S) + len(A))
