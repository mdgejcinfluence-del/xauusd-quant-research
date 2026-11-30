#!/usr/bin/env python3
"""MA-051: capital — documente a partir de l'esperance de validation."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_051')
V = pd.read_csv(O / 'SIGNAL_VERDICT.csv')
(O / 'CAPITAL_SIM.json').write_text(json.dumps({'capital_simule_usd': [1000, 5000, 10000, 20000],
  'esperance_validation_par_trade': V.valid_expectancy.tolist(), 'familles': V.famille.tolist(),
  'note': 'esperance <= 0 => tout capital decroit en esperance; aucun tableau de croissance trompeur'}, indent=1))
print('capital documente')
