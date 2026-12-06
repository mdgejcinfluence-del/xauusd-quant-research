# VEX-010 — NOTE DE LIVRAISON DU TEST COURT DE PARITÉ
Paquet : VEX010/livraison_parite/VEX010_test_parite_MT5.zip (8 fichiers).
Entrée : vex_vectors_input.csv, 1 728 barres synthétiques du scénario
« expansion progressive » (graine fixe, déjà utilisé dans les vecteurs
VEX-008). Référence Python : VEX010_EXPECTED_PYTHON_STATES.csv
(1 728 états attendus ; 12 détections, 8 événements attendus avec la
configuration réduite des vecteurs).
Correction incluse dans le script avant livraison : la lecture de
l'en-tête CSV consommait un seul champ au lieu des 7 (défaut réel
qui aurait décalé toutes les lectures) — corrigé des deux côtés
(mql5/ et livraison), à recompiler par l'utilisateur.
Sortie attendue de l'utilisateur : MQL5\Files\vex_vectors_output.csv.
État de la mission : LIVRÉ, EN ATTENTE DU FICHIER. Aucune parité
déclarée avant comparaison ; aucun backtest long demandé.
