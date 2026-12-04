# FIBO-126 — RAPPORT FINAL : REJETÉE
Spec `SPEC_FIBO_126.json` SHA `bb8dac46…`, préenregistrée registre 746
AVANT calcul. Traduction mécanique figée de la stratégie n°1 de
Benjamin Deleuze (or M45, achat seul sur retracement 38,2, objectif
3R) ; scanner propriétaire non public → pivot fractal(5) et stop au
bas de jambe, déclarés dans la spec. Spread réel inclus (achat ask,
vente bid). 194 trades, 34 mois discontinus 2021-2026.

## Résultats (spread réel inclus)
| Slippage extra | Espérance | Total | PF | Win % | Compte (risque 0,5 %) | DD | p |
|---|---|---|---|---|---|---|---|
| 0 bp (principal) | +0,139 R | +27,0 R | 1,21 | 32,0 % | **+13,7 %** | −11,5 % | 0,130 |
| 2 bp | +0,095 R | +18,5 R | 1,14 | 32,0 % | +8,9 % | −12,3 % | 0,220 |
| 5 bp | +0,029 R | +5,7 R | 1,04 | 31,4 % | +2,2 % | −13,5 % | 0,406 |

Sorties : 127 stops, 46 objectifs (3R), 21 fins de segment. Win rate
32 % pour un RR de 3 (équilibre = 25 %) : cohérent, légèrement positif.
Par année (R) : 2021 −0,0 ; 2022 +10,3 ; 2023 +4,1 ; 2024 +3,8 ;
2025 +10,3 ; 2026 −1,4 — positif presque partout, fort nulle part.

## Le comparateur qui tranche
**Buy & hold or sur les mêmes segments : +88,3 %** (+6,7 % en 2021,
+12,5 % en 2023, +25,4 % en 2025…). La stratégie, au même risque
nominal, fait +13,7 % : elle capture environ **un sixième** du
mouvement de l'or en étant investie par intermittence, avec un DD
compte comparable (−11,5 %). Autrement dit, sur cette période, la
stratégie est un emballage coûteux (194 spreads payés) de l'exposition
à l'or — le bêta fait le travail, le timing en retire.

## Verdict : REJETÉE (critère figé, sans assouplissement)
Deux critères échouent : significativité (p = 0,130 contre 0,000397
exigé) et supériorité au buy & hold (+13,7 % contre +88,3 %). Ce
n'est pas une mauvaise stratégie au sens de Deleuze (elle est
positive après spread réel, régulière par année) ; c'est la
démonstration chiffrée que « positif » ne suffit pas : tant qu'un
achat simple du métal fait 6× mieux, la valeur ajoutée du signal
Fibonacci n'est pas démontrée. Réserve honnête consignée : notre
traduction mécanique (fractal 5, stop au bas de jambe) n'est pas son
scanner propriétaire — mais c'est à la version publique des règles
que la charge de la preuve incombe, et aucune variante (autre niveau,
autre stop, autre timeframe) ne sera testée sous ce numéro.
