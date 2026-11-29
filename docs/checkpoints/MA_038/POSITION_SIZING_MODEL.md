# Modele de dimensionnement (explicite, pas celui du trader)
Regle proportionnelle testee: lot par position = equity x 0,001
(0,10 lot pour 100 USD d equity), arrondi au pas de 0,01 inferieur,
plancher 0,01 (hypothese de lot minimal). Lot fixe de comparaison:
0,01 par position. Plafond: 5 positions (moteur). La regle est un
scenario documente, jamais presentee comme la regle privee de
TRADER_003 (la sienne est proportionnelle au capital avec paliers
observes, MA-030, mais ses paniers n ont pas de stop).