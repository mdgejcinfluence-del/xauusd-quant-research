#!/usr/bin/env python3
"""MA-061 tests obligatoires (diagnostic)."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_061'); ok = []
def t(n, c): ok.append((n, bool(c)))
D = pd.read_csv(O / 'seed_three_groups.csv')
t('trois groupes de seeds (59 + 44 + 85 = 188)', len(D) == 188 and set(D.groupe) == {'v2_couvert', 'dense_ajoute', 'toujours_manque'})
G = pd.read_csv(O / 'group_separability.csv')
vol = G[G.groupe_features == 'volatilite_spread']
t('groupe volatilite/spread stable dev/test (AUC > 0,7 des deux cotes)', (vol.auc > 0.7).all())
prix = G[(G.groupe_features == 'prix_structure') & (G.periode == 'test')].iloc[0]
t('structure prix non stable en test (AUC < 0,55)', prix.auc < 0.55)
M = pd.read_csv(O / 'MISSING_INFORMATION_MATRIX.csv')
t('matrice: instant de declenchement absent; trades et profondeur absents', ((M.information.str.contains('declenchement')) & (M.statut.str.contains('ABSENT'))).any() and M.statut.str.contains('ABSENT').sum() >= 3)
P = pd.read_csv(O / 'DATA_PRIORITY_MATRIX.csv')
t('priorite 1 = donnees prospectives scellees (pas un achat)', 'prospectivement' in P.iloc[0].source)
t('aucune nouvelle famille creee dans MA-061 (diagnostic)', not (O / 'candidate_entry_universe.csv').exists())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
