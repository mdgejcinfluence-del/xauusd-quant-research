#!/usr/bin/env python3
"""MA-056: analyse intermarket des regimes — impossible a executer
faute de couverture; produit le constat chiffre, pas d'estimation."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_056')
C = pd.read_csv(O / 'cycle_dataset_with_exogenous_features.csv')
print('cycles par label:', C.regime_label.value_counts().to_dict())
print('part de cycles avec features exogenes disponibles:', float(C.exogenous_available.mean()))
print('AUCISABLE: aucune comparaison endogenous vs exogenous possible (0 observation exogene aux dates des cycles).')
