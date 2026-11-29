# Moteur de risque REF-C (depuis le code)
Risque mesure en bp par rapport au prix moyen du panier, pas par
rapport au capital (aucun capital n est modelise). Flottant sur mid:
signe*(mid/prix_moyen-1)*10000, recalcule a chaque barre M1.
Stop panier: flottant <= -60bp -> liquidation totale au prix
executable de la barre. Le stop n est pas garanti contre les sauts:
la liquidation s execute au premier prix disponible de la barre de
franchissement (perte realisee observee ~-60 a -75bp). Sans le stop,
le risque de derive est non borne (REF-A: -663bp observes); le
plafond borne l inventaire, pas la perte par panier. Risques non
modelises: marge, appels de marge, liquidite d execution reelle,
glissement intra-barre.