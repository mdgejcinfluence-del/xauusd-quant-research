#!/usr/bin/env python3
"""MA-046: profil intra-minute descriptif des premieres entrees
(bougie de la minute d'entree; descriptif, non programmable sans ticks)."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_046')
bars = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_bars.parquet').set_index('time')
E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
lignes = []
for _, r in E.iterrows():
    t = r.open_time_first.floor('min')
    if t not in bars.index: continue
    b = bars.loc[t]; rng = max(b.high - b.low, 1e-9)
    lignes.append({'basket_id': r.basket_id, 'side': r.side, 'open_time_first': r.open_time_first,
                   'entry_second': r.open_time_first.second,
                   'position_dans_bougie': (r.open_price_first - b.low) / rng if r.side == 'buy' else (b.high - r.open_price_first) / rng,
                   'close_au_dessus_entree_buy': b.close > r.open_price_first, 'close_sous_entree_sell': b.close < r.open_price_first,
                   'range_bougie': rng})
P = pd.DataFrame(lignes); P.to_csv(O / 'intraminute_profile.csv', index=False)
buy = P[P.side == 'buy']; sell = P[P.side == 'sell']
print(f"BUY: position mediane dans la bougie (0=low): {buy.position_dans_bougie.median():.2f} | bougie cloture au-dessus de l'entree: {buy.close_au_dessus_entree_buy.mean()*100:.0f}%")
print(f"SELL: position mediane (0=high): {sell.position_dans_bougie.median():.2f} | bougie cloture sous l'entree: {sell.close_sous_entree_sell.mean()*100:.0f}%")
print('seconde mediane d entree:', int(P.entry_second.median()))
