# RAPPORT D'IMPLÉMENTATION — VEX v1 référentiel Python
Package `vex/` (stdlib uniquement : math, statistics, dataclasses,
hashlib) : config.py (VexConfig + validation + hash), data.py
(modules 1-2), measures.py (modules 3-6 : RV, BV, sauts, Parkinson
de contrôle, profil saisonnier walk-forward, percentiles),
state_machine.py (module 9), uncertainty.py (module 12),
execution.py (module 11), engine.py (modules 5,7,8,10,13,14 +
orchestration). Module 10 : interface présente, toujours
NOT_EVALUATED (direction_enabled=false par défaut).
Chaîne à vetos respectée : aucune détection sans score sain ;
l'exécution ne modifie jamais l'état de marché ; chaque refus et
chaque UNKNOWN sont journalisés avec leur cause.
Défauts trouvés PAR LES TESTS et corrigés pendant la phase :
(1) échelle du Parkinson de contrôle (facteur fenêtre) fausse →
incertitude saturée ; (2) épisode d'expansion jamais clos sur le
chemin DECAY→CONTRACTION → alarmes bloquées à vie (défaut majeur,
détecté par l'écart de comptage contre l'étude, corrigé + test) ;
(3) RV nulle traitée comme manquante (falsy) alors que 25 452
fenêtres M5 réelles ont une RV exactement nulle (prix figés) ;
(4) log(0) sur score nul dans le CUSUM de journalisation ;
(5) STALE trop agressif (une clôture inchangée ≠ flux gelé :
règle portée à 3 barres figées) ; (6) performance O(n²) du profil
saisonnier → structures indexées par créneau (7 s → voir perf).
