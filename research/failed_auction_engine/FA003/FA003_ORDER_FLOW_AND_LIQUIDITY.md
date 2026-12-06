# FA003_ORDER_FLOW_AND_LIQUIDITY — flux et liquidité : ce qui identifierait vraiment un échec d'enchère
Mécanismes (corpus IC-001/M2-001, niveau A pour les cadres) :
- Impact temporaire (liquidité) vs permanent (information) : un échec
  d'enchère « vrai » au sens microstructurel = poussée agressive qui
  rencontre une ABSORPTION (liquidité passive qui se recharge sans
  céder le niveau) puis épuisement des agresseurs.
- Stop clustering (Osler 2003) : les stops concentrés au-delà des
  niveaux fournissent le carburant mécanique du sweep ; leur
  épuisement explique le retour sans invoquer une « intention ».
- Order flow imbalance (Cont-Kukanov-Stoikov 2014) : l'observable roi
  — exige carnet et événements d'ordres.
Ce qui identifierait un échec d'enchère de façon probante : flux
agresseur signé par niveau, profondeur et recharge du carnet,
temps passé par prix AVEC volume. Aucun de ces observables n'existe
sur notre flux CFD M1 bid/ask (pas de carnet, pas de trades signés,
tick volume absent des fichiers et de toute façon PARTIEL).
Interdits permanents rappelés : ne jamais prétendre détecter une
absorption institutionnelle depuis des bougies ; ne jamais renommer
un rejet de prix en « absorption » ; toute définition FA chez nous
est une définition PRIX+TEMPS, et doit être publiée comme telle.
Conséquence pour la conception : la dimension « acceptation » ne
peut être approchée que par son proxy observable — le TEMPS passé
au-delà du niveau et la construction (ou non) d'une zone d'échange
(TPO) — avec la perte d'information assumée et déclarée.
