# Definitions mathematiques (spec 1582d972...)
Unite: position = lot 0,01. Pour un panier de prix d'entrees
p1..pn cote s, PnL unitaire = 0,01 x somme s.(px_sortie - pi);
PnL alloue = w x PnL unitaire. Profit net(f) = PnL moteur -
f x (positions ponderees ouvertes), f dans {0; 0,01; 0,02;
0,05} USD (le spread est deja paye en bid/ask par le moteur).
P0: REF MA-058 w=1. P1 (=A0): E MA-063 w=1. A1: w=2 si classe
haute else 1. A2: w=1,5/1/0,5 selon tercile vol_15m dev.
A3: w=min(2,5; wq x wr'), wr'=1,25/1/0,5; refus si exposition
ponderee >=120; moyenne refusee si >=80. A4: A3 + ajout
gagnant: si s.(px-pm) >= +1,5 USD, >=600 s depuis dernier
ajout, +1 unite au poids w, max 2/panier. A5: A4 + si MFE >=
edge courant, seuil adverse effectif = 0 (breakeven).
Regime: DEFAVORABLE si classe faible ou vol elevee; FAVORABLE
si classe moyenne et vol basse/moyenne; NEUTRE sinon.