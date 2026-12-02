# Points 1-6 (suite) — etat reel, hasard conditionne, protection

## Point 1 — Test dans son etat reel (novembre, etat injecte)
Minutes eligibles (aucune position a lui ouverte): 27 803;
seeds reellement dans ce cadre: 81/89 (8 seeds arrivent pendant
un autre panier). Meilleure regle (30 min/8 USD/H4) DANS ce
cadre: precision +-2 min 3,8%, rappel 9,9% — identique au robot
autonome. La probabilite par minute passe de 0,29% (base) a
2,29% quand la regle tire (x8), mais 97,7% des minutes ou la
regle tire ne sont pas des seeds. Reponse directe: NON, injecter
son etat reel ne fait pas passer de 17/89 a beaucoup plus; ca
supprime les fausses minutes pendant ses paniers, ca ne date
pas ses entrees.

## Point 2 — Par paire: impossible ici, substitut BUY/SELL
Le releve copieur contient 1 seule paire (xauusdc, 397/397).
Recherche separee par cote sur XAUUSD (grille reduite 24 regles
x 2 cotes): cote SELL, meilleur rappel octobre 5 min/3 USD
(rappel ~16% en novembre, precision ~1%); cote BUY encore plus
faible (rappel ~5%, precision 0,7%). Aucune regle par cote ne
date les seeds. Les 6 autres paires: voir point 6, rien dans
nos fichiers ne permet de les analyser.

## Point 3 — Declencheurs par etat de compte (oct+nov)
Apres fermeture: les seeds sont plus proches d'une cloture que
les minutes eligibles (mediane 159 min contre 629; AUC inverse
0,32): P(seed) = 0,62-0,74% dans les 15 min apres une cloture
contre 0,25% apres 60 min+ — tendance x3, pas un declencheur
(28% des seeds seulement dans l'heure qui suit une cloture).
Gain du jour: 75,3% des seeds arrivent quand le PnL realise du
jour est positif (minutes eligibles: 48,1%; AUC 0,62), PnL
median avant seed +51 USD. Paniers deja faits aujourd'hui:
AUC 0,64. Marge libre: aucun seuil visible — a l'entree, 96%
des seeds n'ont AUCUN panier ouvert (flottant median 0), solde
estime median 8 843 USD, AUC du solde 0,48 (nul). Aucun
declencheur de compte dur; seulement "il entre plutot apres
des gains, dans une journee deja active".

## Point 4 — Cas aleatoire conditionne (1 000 tirages, graine 42)
Tirages dans le meme etat (cote H4 + mouvement 30 min contre
>= 4 USD, compte libre), mecanique rejouee a l'identique:
PnL par unite MEDIAN des tirages: +1,71 USD. Vraies seeds
rejouees avec la meme mecanique: +1,68 USD (mediane au 46e
percentile des tirages). Moyenne: tirages +3,22, seeds +1,73.
Paniers gagnants: 86,3% des tirages, 100% des seeds rejouees.
Conclusion nette: son MOMENT d'entree n'est pas meilleur que le
hasard conditionne au meme etat de marche, sur le resultat
median. Ce qui gagne, c'est la mecanique de panier + l'etat
(excursion dans le sens H4), pas le timing. Si un declencheur
fin existe, il est invisible dans prix/etat de compte mesures.

## Point 5 — Protection pour VOTRE copie (ses entrees, votre risque)
Perte flottante theorique par panier (grille 3,28 USD), au lot
copieur actuel le plus eleve observe (0,19/position): a -20 USD
adverse: 3 pos -953 USD, 5 pos -1 277, 7 pos -1 351, 10 pos
-1 351; a -50 USD: 3 pos -2 663, 5 pos -4 127, 7 pos -5 341,
10 pos -6 696 (au lot 0,06: diviser par ~3,2; par unite 0,01:
-71 a -352 USD). Ses 6 paniers longs reels: pires flottants
-308 a -2 277 USD, soit jusqu'a -39% du solde estime du moment
(panier n.0: -2 277 pour un solde de 5 791). Test de coupe sur
ces 6 paniers: couper a -5% du solde aurait coupe 5/6 paniers
(total realise ~ -1 690 USD au lieu de +1 627 reels); a -10%:
5/6 coupes aussi (~ -3 514 USD au lieu de +1 627). La protection
a un prix mesure: elle detruit ses gains longs. Regle concrete
proposee pour votre copie, en connaissance de cause: plafond
6 positions par panier (arrete de copier les ajouts au-dela) ET
coupe du panier a -10% de VOTRE capital; pire cas theorique
alors borne (~ -10% par panier au lieu de -39% observe), au
prix attendu de transformer ses paniers longs gagnants en
pertes borne. Sans coupe, le risque observe est -39% de
flottant sur UN panier: a vous de choisir, chiffres des deux
cotes ci-dessus. (Votre capital/lot exacts ne sont pas dans les
fichiers: table donnee aux lots copieur 0,06 et 0,19.)

## Point 6 — A recuperer sur son profil public (liste exacte)
1. Historique complet des positions sur 6-12 mois (export ou
pages d'historique): date/heure d'ouverture et cloture, paire,
sens, lot, prix — pour les 7 paires, pas seulement XAUUSD.
2. La liste des 7 paires tradees et le poids de chacune
(nombre de trades / volume par paire).
3. Taille du compte maitre ou, a defaut, le ratio de copie
affiche par la plateforme et tout changement dans le temps.
4. Drawdown maximum officiel affiche et courbe d'equity
complete (pas seulement la balance).
5. Lot de base par paire et ses changements dates (0,01 -> ?).
6. Signes manuel vs robot: heures de connexion, activite le
week-end, reactions aux annonces (NFP/CPI/FOMC).
7. Frais du service de copie (les sorties hebdomadaires IWPF
du releve: -4 a -247 USD/semaine) et leur regle de calcul.
8. Tout historique avant septembre 2026 visible sur le profil.

## Verdict
Retrouve et prouve: profil H4, mecanique, contraintes, etat de
compte "apres gains". Non retrouve apres etat reel injecte +
140 + 48 regles + 1 000 tirages: un avantage de TIMING
mesurable — ses entrees valent le hasard conditionne en mediane.
Votre algo propre a donc deux briques solides (etat + mecanique)
et un risque chiffre a proteger (point 5); le declencheur fin,
s'il existe, exigera les donnees du point 6. Demo uniquement.
