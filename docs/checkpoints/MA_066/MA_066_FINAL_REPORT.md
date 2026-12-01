# MA-066 — Conclusion: le moteur sait desormais compter ses frais; la rentabilite nette exploitable n'est toujours pas demontree
Trois avancees mesurees, sur novembre deja lu. Le budget de
friction fonctionne: pilote par la table dev (haute 0,0122,
moyenne 0,0057), il reduit la classe qui absorbe mal les frais
au lieu de grossir pour compenser, et A5 — sans aucun ajout —
obtient la meilleure efficacite du programme (friction de
rupture 0,0140 contre 0,0119 pour A4 et 0,0077 pour P1; PnL
net a 0,01 USD/position: +45, le meilleur). Les renforcements
gagnants conditionnels (spread courant, mode friction) gardent
une contribution positive (+14 contre A5) avec un quart
d'ajouts en moins que la version non conditionnee. Et la
capture partielle rejoint le breakeven au registre des
refutations: fermer tot, meme a moitie apres 2x l'edge,
detruit de la continuation favorable (-36 de partiel realise,
146,9 contre 171,5). Le mur, lui, n'a pas bouge: a 0,02 USD
de slippage par position toutes les politiques perdent, a
0,05 elles perdent beaucoup — avec des couts reels minorants
(commissions et swaps inconnus). Criteres: efficacite couts
amelioree (8: oui, borne); contributions marginales positives
(2,3: oui, faibles); refus des ajouts couteux (4: oui, par
construction mesuree); drawdown (6: inchange, ~-100);
stabilite (7: 5 semaines positives); fuite (9: aucune,
decisions point-in-time); rendement net du capital (1: par
unite de friction oui, en absolu apres couts realistes non).
Verdict final: hypothese A5/A6 renforcee et prete pour un
protocole prospectif separe; A4 reste la candidate gelee;
aucune rentabilite nette exploitable n'est annoncee, aucun
trading reel n'est autorise.