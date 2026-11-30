#!/usr/bin/env python3
"""MA-045: labels de premieres entrees (reutilise MA-044, source MA-043)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_045'); O.mkdir(parents=True, exist_ok=True)
E = pd.read_csv('docs/checkpoints/MA_044/real_initial_entries.csv')
E = E.rename(columns={'open_time_first_serveur': 'open_time_first', 'open_price_first': 'open_price_first'})
E.to_csv(O / 'hfm_m1_initial_entry_labels.csv', index=False)
print(len(E), 'labels exportes')
