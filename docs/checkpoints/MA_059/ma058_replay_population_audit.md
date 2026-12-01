# Audit de la population MA-058 (point critique prealable)
Verifie dans le code et les sorties MA-058: le moteur n'a recu
que (open_first, side) du premier ticket de chaque panier —
jamais les 374 positions une a une, jamais les renforcements
historiques (186 adds). Ses 180 ADD du journal sont ses propres
ajouts (grille 3,0). Les positions sont celles du compte
copieur (volumes du suiveur, pas du maitre). Consequence: la
cible de detection est bien la premiere entree de panier, et
le Cas D de la presente mission (resultat dependant des ajouts
imposes) est exclu par construction.