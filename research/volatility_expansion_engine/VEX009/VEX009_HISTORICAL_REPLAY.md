# REPLAY HISTORIQUE COMPLET (référentiel Python, données du dépôt)
239 328 barres M5 (34 mois M1 bid/ask audités), configuration par
défaut, exécution fraîche de cette mission : 17.0 s.
Résultats : **1049 détections, 1032 événements, 12 faux
départs, 5 interruptions UNKNOWN** — la référence VEX-007
est reproduite à l'identique après les corrections de maturité.
Répartition des états : [['UNKNOWN', 91092], ['NORMAL', 86462], ['EXPANSION_MATURE', 34708], ['EXPANSION', 14013], ['DECAY', 11564], ['TRANSITION', 1093], ['CONTRACTION', 396]]. (La part d'EXPANSION_MATURE
a augmenté par rapport au run VEX-006 : effet attendu et tracé du
second critère de maturité ajouté en VEX-007 ; les comptages
d'événements, eux, sont inchangés.) Identifiants d'événements :
1032 uniques sur 1032 (aucun doublon d'identité).
Premier événement 2021-01-12T01:20:00, dernier 2026-05-31T22:35:00.
Diagnostics, percentiles d'amplitude et persistance sont exercés
par la même exécution (champs d'événements et journaux) ; les
conditions UNKNOWN restent à 38 % sur ce corpus discontinu
(analyse VEX-007 inchangée).
