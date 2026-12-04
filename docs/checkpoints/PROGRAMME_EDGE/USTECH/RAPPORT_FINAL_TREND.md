# USTECH-TREND MA200 + vol-target — RAPPORT FINAL (test n°113)
Spec figée `56f57669` (registre 719). Données existantes 2022→2026-08,
jours de bourse réels, décision à la clôture t appliquée à t→t+1
(aucune anticipation). 56 changements de position en ~4,7 ans,
exposition moyenne 0,59.

## Résultats (coûts 2 bp par changement)
| Mesure | Règle MA200 | Buy & hold | MA150 (stabilité) | MA250 (stabilité) |
|---|---|---|---|---|
| Rendement total | **+70,2 %** | +57,0 % | +61,7 % | +66,7 % |
| Volatilité annualisée | 12,6 % | 24,2 % | 12,5 % | 12,8 % |
| Drawdown max | **−10,4 %** | −37,4 % | −12,4 % | −14,1 % |
| Ratio rendement/\|DD\| | **6,72** | 1,53 | 4,99 | 4,74 |
| Changements | 56 | 0 | 67 | 59 |

Robustesse coûts 6 bp (MA200) : rendement +69,3 %, DD −10,5 %,
ratio 6,63 — quasi inchangé (peu de changements, c'est le point
fort structurel de la règle).

## Par année — règle MA200 vs buy & hold (rendement %)
| Année | Règle | Buy & hold | DD règle | DD B&H |
|---|---|---|---|---|
| 2022 | **0,0 %** | −37,1 % | 0,0 % | −37,4 % |
| 2023 | +21,9 % | +51,0 % | −9,3 % | −10,8 % |
| 2024 | +18,5 % | +23,0 % | −10,4 % | −13,5 % |
| 2025 | +10,4 % | +16,9 % | −9,0 % | −24,8 % |
| 2026 | +6,7 % | +15,0 % | −8,7 % | −11,8 % |

Réponse explicite à la question posée : **non**, la règle ne fait
pas moins bien que le buy & hold — elle le dépasse en rendement
total (+70 % contre +57 %) ET en ratio rendement/drawdown
(6,7 contre 1,5), avec une volatilité moitié moindre. Elle cède
du rendement chaque année haussière (c'est le prix du filtre et du
cap de volatilité), mais évite l'essentiel des baisses.

**Avertissement honnête sur 2022** : le 0,0 % de 2022 n'est PAS une
preuve que le filtre protège en marché baissier. La MA200 exige
200 séances d'historique : avec des données commençant en 2022,
la règle était mécaniquement à plat presque toute l'année, puis
le prix était sous la MA. Le critère 2022 est satisfait par
construction, pas par démonstration. Une vraie évaluation de 2022
exigerait l'historique 2021 (règle active avant la baisse).

## Critère figé, point par point
| Condition | Seuil | Réalisé | Statut |
|---|---|---|---|
| DD réduit vs B&H | ≥ 30 % | **72,1 %** | ✓ |
| Rendement conservé | ≥ 60 % du B&H | **123,1 %** | ✓ |
| 2022 | ≥ −2 % | 0,0 % (à plat par construction, voir avertissement) | ✓ formel, non probant |
| Stabilité MA150 | ±20 % (rendement et DD) | −12,1 % / +18,3 % | ✓ |
| Stabilité MA250 | ±20 % (rendement et DD) | −4,9 % / **+34,8 % sur le DD** | ✗ |

## Verdict (critère figé, aucun assouplissement)
**REJETÉE** — d'une seule condition : le drawdown de la variante
MA250 (−14,1 %) s'écarte de +34,8 % de celui de la règle (−10,4 %),
au-delà de la bande de stabilité ±20 % préenregistrée. C'est la
première règle du projet qui bat son benchmark en rendement et en
ratio ; elle échoue néanmoins au critère tel qu'il a été fixé
avant le calcul, et le critère ne se réécrit pas après coup.
Note supplémentaire, sans effet sur le verdict : le résultat est
un backtest sur une seule trajectoire haussière dominante (2023-
2026), avec un 2022 non probant ; même « retenue », cette règle
n'aurait constitué qu'un candidat pour un forward démo, jamais
une validation. Démo uniquement ; projet clos.
