# Adaptateurs Event Universe
ci_tools/ma053_build_event_universe.convertir() transforme les
sorties des generateurs existants (colonnes time/side: fichiers
MA-048 tick_candidate_signals, MA-050/051) au schema standard, en
remplissant entry_bid/ask/mid/spread depuis la grille 1 seconde a
l'horodatage de l'evenement et en validant chaque evenement.
Aucune famille nouvelle n'a ete inventee dans MA-053; les familles
historiquement negatives restent utilisables comme generateurs.
Verifie de bout en bout dans le dry-run technique (4 evenements
synthetiques convertis et valides).