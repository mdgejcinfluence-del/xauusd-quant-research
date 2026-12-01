# Architecture du moteur d'allocation adaptative (4 couches independantes)
1) Detection (gele, MA-059/063): candidats + score qualite.
2) Regime & confirmations (MA-065): classes dev-apprises —
   REFUTEES sur le test dans cette version (voir
   REGIME_AND_CONFIRMATION.md); la couche existe, son contenu
   actuel ne doit pas etre utilise pour allouer.
3) Allocation (MA-065): multiplicateur borne w (0; 0,5; 1;
   1,25; 1,5; 2; plafond 2,5), plafonds d'exposition ponderee
   120 (entrees) / 80 (reserve classe moyenne); module
   independant, testable seul (A0 == P1 verifie a 0,01 pres).
4) Gestion de panier (gele MA-058/063 dans P1): grille adverse
   inchangee; extensions separees et mesurees: ajouts gagnants
   (A4), profit capture breakeven (A5, negative).
Chaque couche ne lit que l'information disponible a l'instant
de decision; aucun etat n'est partage entre politiques.