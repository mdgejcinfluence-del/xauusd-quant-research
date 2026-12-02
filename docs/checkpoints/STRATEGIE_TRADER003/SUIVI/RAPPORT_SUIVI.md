# Suivi points 1 a 6 — chiffres, sans conclusion prematuree

## Point 1 — Contraintes de comportement (178 paniers, oct+nov)
Simultanes: max 2 (7 paires seulement, toujours un petit panier
oppose dans un long). Cooldown fermeture->seed: minimum negatif
(chevauchements), mediane 138 min, 12,4% a <= 5 min: aucun delai
minimum. Paniers/jour: mediane 4, max 9. Heures 04-19 toutes
representees; minutes diffuses (multiples de 5: 20,2% = hasard);
secondes a 0: 33,7% (attendu 1,7%).
Sens vs tendance: H1 accord 27,5% (contre-tendance), H4 accord
96,1% (barres closes, CI; 95,5% en M1 local). Profil confirme:
repli court terme DANS le sens H4.
Robot v2 (arbre etape 5 + 1 seul panier + filtre H4 + max
9/jour): novembre passe de 825 a 189 paniers — mais seulement
17/89 vrais paniers retrouves a +-15 min (contre 55 avant) et
pire perte flottante d'un panier -343,5 USD au lot 0,01. Les
contraintes reduisent le flot, elles ne retrouvent pas les
moments: le robot reste bloque dans ses propres paniers quand
le trader entre. Le x9 venait surtout de l'absence de filtre
H4 et des paniers simultanes des deux cotes.

## Point 2 — Precision tick (seconde exacte, oct+nov)
Mouvement oriente 10 min: AUC 0,148/0,197 (inverse: 0,85/0,80)
— le signal "excursion contre le sens" existe deja a 10 min.
2 min: 0,665/0,664; 30 s: 0,59/0,50 (faible). Distance au plus
haut/bas oppose 60 min: 0,796/0,770. Vitesse 60 s: 0,678/0,667.
Spread a l'entree: 0,34 contre 0,36 chez les temoins (rien).
Niveaux ronds: AUC 0,51-0,56 selon 5/10/100 USD, distances
medianes quasi identiques seeds/temoins: aucun effet niveau
rond mesurable. Le tick confirme le M1, il ne revele pas de
declencheur plus fin.

## Point 3 — Recherche systematique (280 regles, famille figee)
Les 10 meilleures d'octobre sont toutes "mouvement 30 min +
filtre H4". Meilleure (30 min, 8 USD, H4, cooldown 0):
octobre precision 7,2%, rappel 10,1%, F1 0,084 (125 evenements
pour 89 seeds); novembre sans modification: precision 3,8%,
rappel 9,0%, F1 0,054, 210 evenements. Toutes les regles de la
famille sont mauvaises en precision AU TIMING +-2 min: l'etat
de marche est frequent, le moment exact d'entree de cette
famille ne date pas les seeds. Tableau complet:
point3_toutes_regles.csv (280 regles scorees).

## Point 4 — Seeds ratees par l'union des 10 meilleures regles
125/178 seeds (70%) ne sont retrouvees par AUCUNE des 10
regles. Comparees aux retrouvees, les ratees sont quasi
identiques: mouvement 15 min oriente median -5,45 contre
-5,56 USD; accord H4 median 1 dans les deux groupes; flottant
du compte a l'entree 0 dans les deux; heure mediane 11 h contre
13 h; meme jour median. Aucune variable mesuree ne separe les
ratees des retrouvees: a donnees egales, leur moment ressemble
a un tirage dans le meme etat de marche. News: aucune donnee
d'actualites dans les fichiers, non testable (pas invente).

## Point 5 — Plan B (algorithme propre, pas celui du trader)
Entree: meilleure regle du point 3 (30 min/8 USD/H4), 1 seul
panier, mecanique prouvee (grille 3,28; edges 1,52/1,43/0,86;
delai 354 s), coupe si perte flottante <= -3/5/10% d'un capital
scenario declare de 5 000 USD, plafond 6 ou 10 positions.
Octobre: un seul couple gagne en USD lot 0,01 (10%, plafond 6:
+532,45; pire flottant -426,48), les 5 autres perdent ou sont
plats. Novembre, parametres figes: 207 paniers, profit par
unite +198,68 mais profit reel au lot 0,01: -361,11 USD, pire
flottant -508,17, pire panier -84,69/unite. Le Plan B en l'etat
ECHOUE a la validation novembre: entrees trop frequentes
(207 contre 89) et paniers profonds perdants malgre la coupe.
Il ne doit pas passer en demo comme strategie; c'est une base
de code avec protections, pas un systeme valide.

## Point 6 — Donnees manquantes (une phrase + profil)
Il faudrait surtout 6-12 mois supplementaires de trades+tick
du meme trader pour separer hasard et regle sur les entrees,
et sur son profil public: historique complet des positions
(dates/lots/prix au-dela de decembre), taille du compte maitre
ou ratio de copie affiche, drawdown max officiel, frequence de
connexion/activite (manuel ou robot), et tout changement de lot
de base dans le temps.

## Verdict global actualise
Ce qui est retrouve et prouve: le PROFIL (repli dans le sens
H4, 96%), la MECANIQUE complete (grille, plafond, sortie,
absence de stop), les CONTRAINTES (1 panier, 04-19 h, <=9/jour,
aucun cooldown). Ce qui n'est toujours pas retrouve apres
recherche systematique de 280 regles au tick et en M1: le
declencheur exact du moment d'entree (meilleur F1 0,084;
70% des seeds indistinguables des retrouvees). Ce n'est pas
"non identifiable" par principe: c'est "non retrouve dans ces
donnees, avec ces familles" — la voie restante est plus de
donnees du meme trader (point 6), pas plus de parametres.
Demo uniquement; aucun argent reel.
