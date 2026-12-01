#!/usr/bin/env python3
"""MA-059: analyse d erreurs — seeds manques (couverture),
faux positifs (selectionnes negatifs pour le moteur)."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059')
C = pd.read_csv(O / 'candidate_entry_universe.csv', parse_dates=['ts_candidate'])
S = pd.read_csv(O / 'trader003_seed_entry_labels.csv', parse_dates=['entry_time'])
manques = []
for _, s in S.iterrows():
    m = C[(C.side_candidate == s.side) & (abs((C.ts_candidate - s.entry_time).dt.total_seconds()) <= 60)]
    if not len(m): manques.append({'basket_id': s.basket_id, 'side': s.side, 'entry_time': s.entry_time, 'flow_id': s.flow_id})
M = pd.DataFrame(manques); M.to_csv(O / 'missed_seed_entries.csv', index=False)
print('seeds sans candidat a +-60 s:', len(M), '/', len(S))
if len(M): print(M.flow_id.value_counts().to_dict())
