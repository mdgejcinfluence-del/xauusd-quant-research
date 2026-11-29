# Phase 1 — Second moteur independant
Implementation nouvelle (ci_tools/ma028_independent_engine.py, copie
dans independent_engine/): boucle sur tableaux NumPy, etat explicite,
AUCUNE fonction de decision importee du moteur d origine (celui-ci
n est charge que comme reference a verifier). Comparaison sur les
memes barres certifiees mars-septembre 2026, decision par decision
(ENGINE_COMPARISON.csv, 4 045 lignes): paniers original 4045,
independant 4045; PnL cumule identique au centieme
(14057.51bp des deux cotes); pire flottant identique
(-136.2bp); DIVERGENCES: 0. Chaque panier concorde sur
horodatage, sens, nombre de positions, PnL (tolerance 0,05bp) et
statut ouvert/ferme. Classification: aucune divergence a classer;
la concordance porte sur les decisions individuelles, pas seulement
sur le total.