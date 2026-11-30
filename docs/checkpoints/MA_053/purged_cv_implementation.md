# Composant D — Purged CV + embargo
ci_tools/ma053_purged_cv.py: blocs chronologiques uniquement
(jamais de K-Fold aleatoire); pour chaque bloc test, purge de
tout evenement d'entrainement dont [label_start, label_end]
chevauche l'intervalle test elargi de l'embargo (900 s par
defaut = horizon vertical maximal); rapport par split:
n_train avant/apres, n_purged, n_embargoed, bornes des blocs.
Teste sur intervalles synthetiques chevauchants (purge effective
sur les blocs concernes, total des tests conserve).