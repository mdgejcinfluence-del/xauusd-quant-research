#!/usr/bin/env python3
"""MA-050: simulation de capital — uniquement informative a partir de
l'esperance de validation du signal seul; aucun tableau trompeur si
l'esperance est negative (le rapport le dit)."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_050')
V = pd.read_csv(O / 'SIGNAL_VERDICT.csv')
(O / 'CAPITAL_SIM.json').write_text(json.dumps({'base': 'esperance de validation du signal seul (SIGNAL_VERDICT.csv)',
  'capital_simule_usd': [1000, 5000, 10000, 20000],
  'esperance_validation_par_trade_usd_lot001': V.valid_expectancy.tolist(),
  'note': 'si esperance <= 0, tout capital decroit en esperance; aucun pourcentage de croissance n est simule'}, indent=1))
print('capital sim documentee')
