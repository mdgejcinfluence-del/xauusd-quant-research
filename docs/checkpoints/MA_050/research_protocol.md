# MA-050 — Protocole (fige avant resultats, seq642)
Couche A d'abord: signal seul, execution bid/ask, sorties TP/SL/timeout
de la grille bornee du mandat, choix des parametres sur developpement
(sept.-oct.) uniquement, validation (nov.) lue une fois. Familles:
S1 excursion+rejet tick (rebond depuis extreme 5 min, contexte de
sur-extension M1 |z|>=1,0, spread <=0,45, cooldown 15 min/sens);
S2 = S1 + filtre regime (range 15 min entre quantiles dev 20-90%);
S3 cloture M1 extreme + entree seconde 5 de la minute suivante.
Criteres de passage en Couche B: PF validation > 1,10, expectancy
nette > 0, aucune journee > 40% du profit, trades suffisants.
Couche B seulement si passage: DCA herite MA-043 (grille 3,0;
min 5 min; max 10; edges 1,6/1,4/0,3), protections experimentales.
Sinon: rejet documente, pas de DCA de secours.
