# Contribution du plafond dans REF-C (rappel mesure MA-024 + lecture MA-025)
Le plafond seul ne reduit pas la queue (-704bp) et coute du profit;
combine au stop (REF-C), il borne l inventaire des paniers qui
derive lentement sans franchir -60bp rapidement. Aucune mesure de
MA-025 ne renverse cette attribution: le plafond est un garde-fou
d inventaire, le stop est la protection. Ne pas modifier REF-C.