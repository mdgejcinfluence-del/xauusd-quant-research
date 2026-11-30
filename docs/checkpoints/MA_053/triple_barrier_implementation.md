# Composant B — Triple-Barrier complet
ci_tools/ma053_triple_barrier_labeler.py: entree BUY au Ask /
sortie au Bid, SELL au Bid / Ask (teste unitairement des deux
cotes); barrieres TP/SL en USD + barriere verticale en secondes;
labels +1/-1/0 avec raison; sorties completes: prix d'entree et
de sortie executables, PnL net/brut/couts, return_per_risk,
time_to_exit, MFE/MAE et leurs temps, prix des barrieres, et
l'intervalle [label_start_ts, label_end_ts] qui alimente le
purging. Fonctionne sur grille reguliere ou serie de ticks
alignee (searchsorted, aucun acces futur au-dela de l'horizon).