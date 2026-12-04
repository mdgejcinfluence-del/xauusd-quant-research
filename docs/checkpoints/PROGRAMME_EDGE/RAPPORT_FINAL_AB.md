# A+B (MA200 + retour RSI2) — RAPPORT FINAL (test n°118)
Spec figée `1682ead6` (registre 729 ; numérotée 115 par
l'utilisateur, compteur projet réel 118, seuil corrigé 0,05/118).
Découpe timeline USTECH : dev < 2019-05-24, val < 2022-12-27,
test lu une seule fois. Coûts du critère : 4 bp/côté + swap 5 %.

## Moteur B seul — résultats (en R, 1R = 0,5 % risqué)
| Segment | n | Réussite | PF | Espérance R | Pire | DD (R) | Durée |
|---|---|---|---|---|---|---|---|
| Développement | 112 | 67,0 % | 1,473 | **+0,089** | −1,41 | −5,8 | 3,8 j |
| Validation | 58 | 69,0 % | 1,180 | **+0,044** | −1,04 | −4,6 | 3,7 j |
| **Test final** | 92 | 79,3 % | 2,042 | **+0,115** | −1,04 | −4,5 | 3,9 j |
| **Total** | **262** | 71,8 % | **1,508** | **+0,088** | −1,41 | −6,8 | 3,8 j |

Par indice (total) : US500 +0,156R (PF 2,05, n 105) ; DAX
+0,070R (PF 1,43, n 67) ; USTECH +0,022R (PF 1,11, n 90).
C'est la première règle du projet positive sur les trois segments.

## Années de crise (exigées séparément)
| Année | n | Espérance R | PF | Verdict année |
|---|---|---|---|---|
| 2015 | 28 | +0,098 | 1,67 | ✓ |
| 2016 | 16 | −0,067 | 0,73 | ✗ (léger) |
| 2018 | 20 | **−0,178** | 0,53 | ✗ |
| 2020 | 16 | −0,033 | 0,90 | ✓ (proche de zéro) |
| 2022 | 7 | **−0,450** | 0,09 | ✗ (peu de signaux : prix rarement > MA200) |
Toutes les autres années sont positives (détail : `ab_resultats_finaux.json`).

## Hasard, stabilité, significativité
- Hasard conditionné (validation+test, 1 000 tirages, mêmes
  tendance/sortie/stop) : espérance réelle +0,088R contre p90 du
  hasard +0,114R → **80,9e percentile < p90 exigé**.
- Stabilité (espérance totale à 2×, doit être > 0 partout) :
  RSI<15 +0,076 ✓ ; MA10 +0,080 ✓ ; stop 2ATR +0,104 ✓ ;
  stop 4ATR +0,059 ✓ ; **RSI<5 : −0,001 ✗** (122 trades).
- Significativité : t = 2,06, p ≈ 0,040 — positif au seuil usuel
  mais **très loin du seuil corrigé 0,05/118 ≈ 0,00042**. Honnêtement :
  le résultat ne survit pas à la correction du nombre de tests.

## A, B, A+B (période complète, quotidiens)
| Portefeuille | Rendement/an | Vol | Sharpe | DD max | Rdt/DD |
|---|---|---|---|---|---|
| A seul (MA200) | +4,6 % | 10,1 % | 0,494 | −22,6 % | 4,05 |
| B seul | +1,0 % | 1,4 % | 0,668 | −3,8 % | 3,87 |
| **A+B** | +5,5 % | 10,9 % | **0,546** | −24,0 % | 4,89 |
| Buy & hold (référence) | +9,5 % | 14,6 % | 0,692 | −32,4 % | 8,31 |

## Critère figé, point par point (moteur B)
| Condition | Seuil | Réalisé | Statut |
|---|---|---|---|
| Nombre de trades | ≥ 150 | 262 | ✓ |
| PF à 2× les coûts | ≥ 1,3 | 1,508 | ✓ |
| Espérance dev/val/test | > 0 partout | +0,089 / +0,044 / +0,115 | ✓ |
| 2018 / 2020 / 2022 | ≥ −0,05R | −0,178 / −0,033 / −0,450 | ✗ / ✓ / ✗ |
| Hasard conditionné | > p90 | 80,9e percentile | ✗ |
| Stabilité 5 variantes | esp. > 0 partout | RSI<5 à −0,001 | ✗ |
| Seuil corrigé 118 tests | p < 0,00042 | p ≈ 0,040 | ✗ |

## Verdict
**Moteur B : REJETÉ** — malgré la meilleure performance jamais
obtenue dans ce projet (positive en développement, validation ET
test final, PF total 1,51). Il échoue à quatre conditions figées :
2018 et 2022 négatives, hasard seulement au 81e percentile,
variante RSI<5 à zéro, et significativité 100× au-dessus du seuil
corrigé pour 118 tests. Conformément à la spec, le simulateur de
challenge n'est PAS lancé (il était conditionné à la survie de B)
et aucune variante supplémentaire n'est testée.
**A+B** : sa condition propre (Sharpe 0,546 > 0,494 pour A seul)
est formellement remplie, mais A+B embarque un moteur B non
retenu : l'ensemble n'est donc **pas validé**. Le buy & hold reste
au-dessus des deux en Sharpe (0,692) sur la période.
Si ce résultat devait un jour être poursuivi, ce serait par un
forward démo préenregistré (données nouvelles, pas un retest du
même historique). Démo uniquement ; projet clos.
