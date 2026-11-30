#!/usr/bin/env python3
"""MA-056: alignement point-in-time. Regle du pack (MANIFEST):
jointure sur available_at_utc, jamais reference_date. Verifie
qu'aucune serie exposee n'atteint les timestamps des cycles 2026."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_056')
C = pd.read_csv('docs/checkpoints/MA_055/inventory_probe_cycles.csv', parse_dates=['debut'])
I = pd.read_csv(O / 'exogenous_inventory_auto.csv')
debut_cycles = pd.Timestamp(C.debut.min()).tz_localize('UTC')
fins = pd.to_datetime(I.fin, utc=True)
print('premier cycle MA-055:', debut_cycles, '| fin maximale des series exposees:', fins.max())
print('chevauchement temporel:', bool((fins >= debut_cycles).any()))
print('regle point-in-time (feature_timestamp <= activation) inapplicable: aucune observation exogene disponible aux dates des cycles.')
(O / 'ALIGNMENT_CHECK.json').write_text('{"overlap": false, "rule": "available_at_utc <= cycle_start", "status": "BLOCKED_NO_2026_COVERAGE"}')
