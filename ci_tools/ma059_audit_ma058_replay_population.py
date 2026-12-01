#!/usr/bin/env python3
"""MA-059 audit: qu'a exactement recu le moteur en MA-058?
Reponse verifiee dans le code et les sorties: uniquement
(open_first, side) du premier ticket de chaque panier."""
import pathlib
import pandas as pd
O58 = pathlib.Path('docs/checkpoints/MA_058'); O = pathlib.Path('docs/checkpoints/MA_059'); O.mkdir(parents=True, exist_ok=True)
R = pd.read_csv(O58 / 'forced_entry_replay_results.csv')
LOG = pd.read_csv(O58 / 'forced_entry_replay_decision_log.csv')
B = pd.read_csv(O58 / 'trader003_baskets_normalized.csv')
print('paniers rejoues:', R.basket_id.nunique(), '| moteurs:', R.moteur.unique().tolist())
print('evenements du journal:', LOG.event.value_counts().to_dict())
print('profondeur moteur M1 (ses propres ajouts):', R[R.moteur == 'M1_iroharo_like'].n_positions.describe().round(2).to_dict())
print('positions individuelles du statement:', B.n_positions.sum(), '(jamais injectees une a une)')
