# AUDIT DES DONNÉES (réutilise l'audit VEX-004, vérifié)
Disponible dans le dépôt : barres M1 bid/ask XAUUSD (34 mois non
contigus, 1 196 640 lignes, empreintes au manifeste VEX-004),
EURUSD bid/ask, barres indices ; fuseau des timestamps non confirmé.
Suffisant pour : niveaux de la veille/session, TPO (temps par
niveau), excursions/réintégrations causales, spread conditionnel.
Insuffisant pour : volume par niveau (tick volume = cotations,
PARTIEL seulement — ETUDE-VOLUME-001), agresseur/delta, carnet,
POC volume fidèle (substituer le POC-TPO en le déclarant).
Données tick historiques : corpus 685 M rapporté, non ré-inventorié
(même statut que pour VEX). Aucune acquisition nouvelle demandée
à ce stade ; si l'étude devait exiger le volume réel par niveau,
la voie documentée reste les données futures (EXT-016, Databento) —
décision fondateur séparée, pas un prérequis de FA-001.
