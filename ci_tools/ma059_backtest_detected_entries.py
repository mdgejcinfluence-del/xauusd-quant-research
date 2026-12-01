#!/usr/bin/env python3
"""MA-059: backtest economique — relit detected_entries_economics
(produit par le selecteur outcome, moteur deja rejoue candidat
par candidat en isolation, cooldown documente comme limite)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059')
R = pd.read_csv(O / 'detected_entries_economics.csv'); print(R.to_string())
print('Reference MA-058 (entrees trader forcees): expectancy +1,522/unite, PF implicite eleve, 188 paniers.')
