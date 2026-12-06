# CONDITIONS D'EXÉCUTION (séparées de la détection)
Le module 11 ne dit jamais « le marché est bon » ; il dit si
l'événement, s'il devait un jour être exploité par un système
aval, se présente dans des conditions mesurées acceptables.
Statuts : EXEC_OK / EXEC_DEGRADED (causes listées) / EXEC_BLOCKED.
Causes évaluées : spread courant au-delà du quantile configuré de
sa distribution par état et créneau (table mesurée dans l'étude :
médiane ~1,7-1,9 bp à l'alarme ; créneau 21h-23h heure enregistrée
à 2,3-3,6 bp — OBSERVATION d'étude, paramètre désactivable, pas un
veto universel tant que fuseau et broker ne sont pas confirmés) ;
qualité des données dégradée ; événement trop âgé (fraîcheur) ;
spread absent → BLOCKED (jamais de valeur supposée) ; slippage :
NON modélisé en v1 (inconnu FTMO) — le statut le déclare dans
execution_causes: ["SLIPPAGE_NOT_MODELLED"] tant qu'aucune mesure
broker n'existe. Aucune condition d'exécution ne modifie l'état
de marché ; les deux vérités sont journalisées séparément.
