# ALGO V1 propre — resultats (demo uniquement, aucun argent reel)

Regles: sens H4, entree excursion 30 min contre le sens >= X,
1 panier, grille 3,28 USD (delai 354 s), sortie prix moyen +
1,52/1,43/0,86 USD, heures 04-19, age max 24 h, moteur tick 5 s.

## Point 1 — Choix du seuil (octobre) puis novembre fige
Octobre, profit USD au lot 0,01 par seuil X: 3 USD -> +917,69
(417 paniers); 4 USD -> +1 009,15 (348); 5 USD -> +873,58
(295); 6 USD -> +765,37 (267). X = 4 fige (regle de choix
preenregistree). Novembre sans modification: 483 paniers,
profit +352,83 USD lot 0,01, paniers perdants 0,4% — mais pire
panier -679,37 USD et pire flottant -1 029,47 USD sur UN panier.
Lecture: la mecanique gagne petit et souvent (profit moyen par
panier: 2,90 USD en octobre, 0,73 en novembre), la queue mange
tout: un seul panier de novembre perd 2x le profit du mois.
483 paniers contre 89 chez le trader: l'algo sur-trade.

## Point 2 — Trois protections (capital scenario 5 000 USD,
## lot de comparaison 0,10/position sauf (c), oct+nov)
(a) Plafond 6 seul: profit net +991,90 USD, pire flottant
-7 449 USD = -149% du capital (un panier peut tuer le compte),
probabilite de ruine bootstrap (1 000 chemins): 64%.
(b) Coupe a -10% du capital (plafond 10): profit net -4 683,80
USD, pire flottant borne a -12,0%, paniers perdants 5,5%,
ruine 60,5%. La coupe transforme la strategie en perdante:
elle realise en serie les pertes que la mecanique attendait
de voir revenir.
(c) Lot reduit calcule 0,04 (panier plein a -50 USD = 30% du
capital au maximum): profit net +5 788,41 USD a ce lot (a
comparer en % du capital, pas en USD contre (a)/(b) qui sont
au lot 0,10), pire flottant -4 375 USD = -87,5% du capital sur
le pire panier reel de novembre, ruine 6,7%.
Conclusion du point: aucune protection ne rend l'algo sain a
ces tailles. (b) protege le capital mais tue le profit; (a)
et (c) laissent un pire flottant de -87 a -149% du capital.
Le probleme n'est pas le reglage de la protection, c'est le
pire panier de la mecanique sans stop (-679 USD lot 0,01).

## Point 3 — Pire cas
Plus fortes tendances 6 h des ticks (24/09-30/11): fenetre du
20/11 (+151 USD en 6 h): l'algo, aligne H4, y gagne +16,11 USD
lot 0,01 avec pire flottant -11,09 — une tendance forte DANS le
sens H4 l'aide; le danger est le retournement/contre-tendance
apres entree. Mouvement adverse simule -100 USD sans retour,
panier plein (10 positions): perte flottante -852,40 USD par
unite 0,01; au lot 0,04: -3 410 USD; au lot 0,10: -8 524; au
lot 0,19 (copieur): -16 196. Survie (hors marge, non
documentee): il faut un capital au moins egal a ces montants;
a 5 000 USD, seuls les lots <= ~0,05 survivent a -100 USD, et
le pire panier REEL de novembre (-1 029 lot 0,01) exige deja
~1 029 USD de capital par tranche de lot 0,01 engagee.

## Point 4 — Limites honnetes
Donnees: ticks 24/09-30/11/2026 (~68 jours calendaires, ~43
jours de trading sur oct+nov), 178 paniers du trader, 831
paniers de l'algo sur 2 mois. Le marche de la fenetre est
majoritairement baissier et tendanciel (or ~4 350 -> ~3 655):
un seul regime, deux mois, une seule paire.
Ce que ca permet de conclure: la mecanique excursion+H4+panier
gagne petit/souvent dans CE regime; sa queue (-679 a -1 029 USD
par panier au lot 0,01) est reelle et mesuree; aucune des 3
protections testees ne la rend sure et profitable a la fois.
Ce que ca ne permet PAS: extrapoler a une annee, a un marche
range ou haussier violent, a d'autres paires, ni annoncer un
rendement. Deux mois ne contiennent ni un krach haussier
soutenu contre des ventes, ni un range long qui use la grille.
Avant tout argent reel: 6-12 mois de donnees supplementaires,
forward test en demo sur plusieurs regimes, et une reponse au
probleme du pire panier (la coupe simple ne marche pas:
point 2b). En l'etat: NE PAS deployer, meme en petit.
