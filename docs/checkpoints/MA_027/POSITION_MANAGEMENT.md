# Gestion des positions REF-C (depuis le code)
Renforcement: a chaque barre suivante, si le mid s est deplace contre
la position d au moins 7,8bp par rapport au DERNIER prix d entree
(-signe*(mid/dernier-1)*10000 >= 7,8), ajout d une position au prix
executable courant (Ask si long, Bid si court). Plafond: 5 positions
au total; a 5, aucun renforcement supplementaire, le panier attend
cible, stop ou censure. Lot: unitaire constant (abstraction du
moteur; ne pas confondre avec le lot proportionnel au capital du bot
reel). Prix moyen: moyenne simple des prix d entree (ponderation
egale par construction). Un seul panier a la fois.