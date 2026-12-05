# FICHE — TENDANCE LENTE (compte personnel, pas un challenge)
Règle figée (voir SPEC.md, inscrite avant calcul) : long si clôture
D1 > MA200 D1, à plat sinon ; taille = min(1 ; 0,10/vol réalisée
20 j) ; rebalancement seulement si l'écart dépasse 10 % relatif ;
aucun levier >1, aucun short. Signal à la clôture, position le
lendemain. **Preuve : NON CONCLUANTE par construction** — ces
données USTECH/US500 D1 2012-2026 ont déjà inspiré/testé cette
famille (TREND-113, PROPFIRM-114, AB-118, portefeuilles, rejeu
edge_finder « non concluant »). Ceci est une fiche de décision
personnelle, pas une validation. Démo uniquement.

Données : D1 projet (Dukascopy) 2012 → 2026-08, prolongé au
2026-12-05 pour USTECH depuis les M1 collectées. Financement CFD
long en SCÉNARIOS (3/5/7 % par an sur le notionnel exposé) — le swap
réel du broker n'a jamais été mesuré. Coûts : 2 et 6 bp du
notionnel échangé à chaque rebalancement.

## 1. Résultats nets de financement (2012 → 2026)
| Marché / scénario | Stratégie : rendement total | Stratégie : DD max | Stratégie : Sharpe | Buy & hold NET : rendement | Buy & hold NET : DD max | Changements de position |
|---|---|---|---|---|---|---|
| USTECH, fin 3 %, coût 2 bp | +149,2 % | −16,7 % | 0,82 | +668,4 % | −37,1 % | 403 (28 entrées) |
| USTECH, fin 5 %, coût 2 bp | +121,0 % | −17,6 % | 0,72 | +503,9 % | −38,3 % | 403 |
| USTECH, fin 5 %, coût 6 bp | +115,4 % | −18,1 % | — | +503,7 % | −38,3 % | 403 |
| USTECH, fin 7 %, coût 6 bp | +91,0 % | −19,4 % | 0,60 | +374,5 % | −39,4 % | 403 |
| US500, fin 3 %, coût 2 bp | +79,3 % | −16,5 % | 0,58 | +314,2 % | −32,5 % | 296 (29 entrées) |
| US500, fin 5 %, coût 2 bp | +55,9 % | −17,9 % | 0,45 | +228,9 % | −32,6 % | 296 |
| US500, fin 7 %, coût 6 bp | +32,1 % | −19,5 % | 0,30 | +161,1 % | −32,7 % | 296 |

**Réponse nette à la question posée** : non, nets de financement,
elle ne bat pas le buy & hold en RENDEMENT — elle en fait 3 à 5 fois
moins, dans tous les scénarios. Elle le bat en DRAWDOWN (environ
moitié moindre : −17 à −19 % contre −33 à −39 %) et c'est tout.
Le financement pénalise davantage le buy & hold (exposé 100 % en
permanence ; la stratégie ~79 % des jours, poids moyen 0,64 sur
USTECH quand elle est investie), mais pas assez pour inverser le
classement en rendement. Ratio rendement/DD : stratégie ≈ 6,9
(USTECH fin 5) contre ≈ 13,2 pour le buy & hold net — même par
unité de drawdown, le buy & hold reste devant sur cette période.

## 2. Années qui comptent (stratégie vs buy & hold net, fin 5 %, coût 2 bp)
| Année | USTECH stratégie | USTECH B&H net | US500 stratégie | US500 B&H net | Lecture |
|---|---|---|---|---|---|
| 2015 | −4,3 % | +4,1 % | −7,6 % | −4,9 % | Aller-retours perdants (whipsaw) + financement |
| 2016 | −8,5 % | +0,4 % | +0,6 % | +4,5 % | La protection coûte en marché plat |
| 2018 | +0,1 % | −5,3 % | −5,6 % | −10,0 % | La stratégie protège (surtout USTECH) |
| 2020 | +18,0 % | +41,3 % | +4,0 % | +11,7 % | Sortie sur le krach puis retour tardif : elle prend ~la moitié de la reprise |
| 2022 | −6,5 % | −35,6 % | −10,1 % | −22,8 % | Année où elle sert : perte divisée par ~3-5 |
| 2026 (partielle) | −2,1 % | +2,0 % | +4,4 % | +9,1 % | Derrière, sans drame |

Pire période sous l'eau : **~19 à 33 mois** pour la stratégie
USTECH selon le scénario de financement (29,7 mois à 5 %), ~31 à
59 mois sur US500 (58,7 mois au pire scénario) — « sous l'eau moins
profond, mais parfois très longtemps » : c'est le prix réel de
cette fiche, à accepter avant tout engagement personnel.

## 3. Pourquoi pas les 3 derniers mois seuls
Septembre-décembre 2026 contient **7 changements de position**
(81 jours de bourse). Sept décisions ne peuvent rien prouver :
l'écart-type d'une moyenne sur 7 événements rend tout intervalle
de confiance inutilisable, et 3 mois ne contiennent ni krach ni
marché plat prolongé — les deux régimes qui font la différence
entre cette stratégie et le buy & hold. Ils servent au forward
(exécution), pas à la preuve.

## 4. Dimensionnement petit compte (USTECH, poids moyen investi 0,64 ; max 1,0)
Plus petite taille broker (HYPOTHÈSE à vérifier dans les
spécifications MT5 de votre broker, comme pour l'EA ORB) : lot
minimum 0,01 sur NAS100-type à 1 $/point/lot, prix ~30 000 →
**notionnel minimum ≈ 300 $**, par pas de ~300 $.

| Compte | Position typique (poids 0,64) | Position max (poids 1,0) | Perte au DD historique max (−17,6 %) | Faisable au lot min 300 $ ? |
|---|---|---|---|---|
| 500 $ | 320 $ | 500 $ | −88 $ | Limite : 1 lot min = 300 $ ≈ la position typique ; impossible de sous-pondérer les jours de faible poids cible (<0,6) sans dépasser la cible |
| 1 000 $ | 640 $ | 1 000 $ | −176 $ | Oui (2 pas de 300 $ ≈ 600 $) |
| 5 000 $ | 3 200 $ | 5 000 $ | −880 $ | Oui, granularité correcte |
| 10 000 $ | 6 400 $ | 10 000 $ | −1 760 $ | Oui |

La « perte maximale historique » est le drawdown passé, pas un
plafond garanti : un krach plus rapide que 2022 peut faire pire,
et le financement continue de courir pendant les mois sous l'eau.

## 5. Plan de forward démo (3 mois minimum, paramètres figés)
- Compte démo 5 000 $, USTECH D1, règle ci-dessus sans aucun
  réglage ; rebalancement évalué à chaque clôture D1 (calcul
  tableur ou script identique à la SPEC, journalisé).
- Journal quotidien (une ligne/jour) : date, clôture, MA200,
  vol 20 j, poids cible, poids actuel, rebalancement oui/non et
  notionnel échangé, spread constaté, swap/financement réellement
  débité par le broker (C'EST la mesure qui manque : la relever
  chaque jour), equity, écart avec la trajectoire recalculée le
  soir même sur les mêmes prix.
- Critères d'arrêt écrits d'avance : (i) drawdown démo > **8 %**
  depuis le départ → arrêt et bilan ; (ii) écart anormal =
  position ou poids différent de la règle recalculée pendant plus
  d'1 jour de bourse, ou financement débité différent du scénario
  7 % annualisé de plus de 20 % relatif sur 20 jours → arrêt et
  explication avant toute reprise ; (iii) aucun arrêt « parce que
  ça baisse » sous les 8 % : les baisses de 2022 font partie du
  contrat de cette stratégie.
- Au bout de 3 mois, le bilan compare : financement réel mesuré
  vs scénarios 3/5/7 %, coûts réels par rebalancement vs 2/6 bp,
  fidélité d'exécution. Il ne jugera PAS la rentabilité (voir §3).

## Conclusion de la fiche
En rendement net de financement, le buy & hold gagne largement ;
en drawdown, la tendance lente divise la perte maximale par ~2 et
transforme 2022 (−35,6 %) en −6,5 %. C'est un choix de confort et
de survie psychologique, payé en rendement — et la preuve reste
**non concluante** (données déjà lues, effet déjà rejugé « non
concluant » par l'outil du projet). Aucun compte réel.
