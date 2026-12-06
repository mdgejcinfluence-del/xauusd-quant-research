# DONNÉES ET DÉPENDANCES (vérifiées vs manquantes)
Vérifié dans le dépôt : barres M1 bid/ask XAUUSD + EURUSD
2021-2026 (fichiers mensuels, colonnes bid_o/h/l/c, ask_o/h/l/c) ;
barres indices (USTECH présent) ; infrastructure DuckDB/Polars
du projet. Le corpus ticks 685 M reste « rapporté, non
ré-inventorié depuis cet environnement » (packs externes non ouverts).
Manquant et bloquant pour quoi : calendrier d'annonces historique
(bloque la validation propre de la classe saut F4 — proxy heures
connues à déclarer) ; spécifications FTMO/MT5 du symbole (bloque
toute affirmation d'exécution réelle — relevé démo à faire) ;
sens agresseur/carnet/volume réel (bloque toute couche order
flow — hors cœur VEX) ; barres bid/ask avant 2021 dans le dépôt
(bloque la sous-période baissière longue — corpus ticks à
ré-inventorier ou période d'étude réduite et déclarée).
Dépendances logicielles : aucune nouvelle ; calculs récursifs
simples compatibles MT5 (EWMA/CUSUM/percentiles) si codage un
jour autorisé ; GARCH/BOCPD = hors ligne Python (recherche),
jamais dans la boucle MT5.
Règle : chaque manque est déclaré dans le préenregistrement ;
aucune approximation silencieuse.
