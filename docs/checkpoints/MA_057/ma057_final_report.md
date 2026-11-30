# MA-057 — Conclusion Cas C (et Cas D pour le rescue): les signaux sont mauvais a la source, pas seulement mal executes
La question etait tranchee proprement: meme signal, meme
chemin, seule la transformation change. L'atlas donne la
reponse avant tout backtest: apres S1 comme apres C1, le prix
executable median a 15 minutes est negatif (-0,94 a -1,22 pour
S1; -0,38 a -0,57 pour C1) — il n'y a pas d'avantage
directionnel a transformer. Chaque ingenierie testee ameliore
la perte a la marge (le delai de 120 s divise celle de S1 par
trois; la limite a 0,80 USD l'ameliore de moitie) et aucune ne
la renverse, ni en developpement ni en validation, ni sous
quatre structures de payoff, ni apres filtrage no-trade compare
a l'acceptation aleatoire. Le rescue, lui, fait exactement ce
que le Cas D decrit: win rate en forte hausse, queues aggravees
(pire trade -13,05 USD), expectancy inchangee ou pire.
Reponse a la phrase finale du mandat: on perd parce que les
signaux sont mauvais; la transformation maladroite aggrave,
elle n'explique pas. Avec MA-050/051 (signaux), MA-054
(gestion), MA-055/056 (contexte), MA-057 ferme la derniere
couche: il ne reste, pour ces occasions et ces donnees, aucun
etage de la pile ou l'esperance devienne positive. Toute suite
devra apporter des occasions nouvelles ou des donnees nouvelles
— pas une septieme transformation. Aucune rentabilite annoncee;
aucun trading reel.