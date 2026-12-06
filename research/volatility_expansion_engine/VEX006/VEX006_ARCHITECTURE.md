# ARCHITECTURE IMPLÉMENTÉE (conforme VEX-005)
Cœur déterministe sans E/S (measures, state_machine, uncertainty,
execution sont des fonctions/classes pures) ; engine.py orchestre
et journalise ; config hashée (sha256 tronqué) dans chaque
événement ; event_id déterministe = hash(instrument, timestamp,
version, config). Aucune dépendance externe. Aucune fonction
d'ordre, aucun accès compte, aucun réseau (test_no_order_capability).
