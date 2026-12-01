# Definitions mathematiques des politiques (spec 170dd6ed...)
P1, A4: gelees, reproduites a 0,01 USD (89,25; 179,41/799
ajouts) — test d'integration permanent. A5: w_A3(classe,
tercile vol) module par le mode friction de la classe;
plafonds d'entree 120/80 positions ponderees inchanges.
A6: A5 + ajout gagnant si et seulement si: panier MODE1,
s.(px-pm) >= +1,5 USD, >= 600 s depuis le dernier ajout,
spread courant (ask-bid de la barre) <= mediane dev, max 2.
Chaque ajout coute spread courant + f et n'est jamais un
renforcement adverse (la grille 3 USD de P1 reste la seule
mecanique adverse, gelee). A7: A6 + si MFE >= 2 x edge et au
moins 2 positions, fermeture de la moitie (arrondi superieur)
au prix courant, profit realise immediatement, reste conserve
avec le hard stop d'origine; explicitement PAS un breakeven
anticipe.