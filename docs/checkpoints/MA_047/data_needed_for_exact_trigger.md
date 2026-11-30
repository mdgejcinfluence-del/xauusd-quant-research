# Donnees necessaires pour identifier le trigger exact
1. Ticks bid/ask HFM XAUUSDc, septembre-novembre 2026, horodatage seconde ou milliseconde.
2. Spread reel au moment de chaque ordre du statement.
3. Prix bid/ask exact a l'instant des 188 premieres entrees (et des renforcements, pour controle).
4. Logs de l'EA ou journal de signaux du compte maitre, si accessibles.
5. Parametres du robot (seuils, horaires, etat), si disponibles.
6. Historique tick continu couvrant aussi les periodes sans trade (pour construire de vrais negatifs tick).
Sans ces donnees, poursuivre la recherche sur M1 risque de
produire de l'overfitting: les hypotheses testables proprement
en OHLC M1 ont ete epuisees par MA-043 a MA-046. La recherche
exploratoire sur le trigger est arretee proprement.