# Composant F — PBO/DSR (implementations minimales)
ci_tools/ma053_pbo_dsr.py fournit deflated_sharpe_ratio
(formulation Bailey/Lopez de Prado: Sharpe deflate par le nombre
d'essais N declare, asymetrie et kurtosis de la serie) et
probability_of_backtest_overfitting (blocs chronologiques
combinatoires IS/OOS, part des combinaisons ou le meilleur IS
est sous la mediane OOS). Ce sont des squelettes de reference:
ils tournent (dry-run: DSR calcule avec N=296, PBO sur matrice
synthetique), mais leurs sorties sur donnees synthetiques n'ont
aucune signification economique et ne doivent jamais etre citees
comme resultats. Calibration sur series reelles: MA-054.