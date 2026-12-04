# USTECH-CAL C1/C2/C3 — RAPPORT FINAL (spec b4df5d43, registre 714)

Trois corrections d'implémentation déclarées au registre AVANT la
lecture du test (715-717) : source ATR limitée aux vrais jours de
bourse RTH (barres plates dimanche/feriés émises par Dukascopy →
ATR ≈ 0 et stops dégénérés). Règles économiques inchangées
(1×ATR(14) 15min, flat 15h55, coûts 6/9 bp). Test lu une seule fois.

| Règle | n total | Dev (2×) | Val (2×) | Test (2×) | PF test | Test (3×) | Hasard val | Bonferroni 112 |
|---|---|---|---|---|---|---|---|---|
| C1 fin de mois | 223 | −0,040 R (n 112) | −0,544 R (n 56) | **−0,229 R** (n 55) | 0,80 | −0,467 R | 19,7ᵉ pct | t=−1,75, ns |
| C2 retournement OPEX | 247 | −0,390 R (n 121) | −0,717 R (n 59) | **−0,424 R** (n 67) | 0,64 | −0,627 R | 8,1ᵉ pct | t=−2,34, ns |
| C3 continuation ouverture | 1 087 | −0,122 R (n 535) | −0,076 R (n 277) | **−0,322 R** (n 275) | 0,71 | −0,536 R | 72,7ᵉ pct | t=−1,67, ns |

Par année (esp. R à 2×) : C1 : 2022 −0,01 ; 2023 +0,16 ; 2024 −0,79 ;
2025 −0,63 ; 2026 +0,42 (instable, aucun segment de confirmation
positif). C2 négative les 5 années. C3 : 2022 +0,04 ; 2023 −0,28 ;
2024 +0,03 ; 2025 −0,22 ; 2026 −0,47. Aucune règle n'atteint
150 trades en validation+test avec PF ≥ 1,3 ; toutes échouent au
critère figé sur plusieurs conditions à la fois. **C1, C2, C3 :
REJETÉES.** Détail machine : `cal_resultats_finaux.json`,
`cal_references_val.json`, `cal_trades.csv`.

## Conclusion finale du projet (10 lignes)
1. Projet clos : aucun edge rentable démontré, aucun modèle validé, profitable_edge = False partout.
2. La mécanique du trader copié (grille) est comprise et répliquée ; son déclenchement reste indiscernable du hasard.
3. Grilles XAUUSD : gains possibles mais risque de flottant catastrophique — dangereuses, non déployables.
4. Risque défini XAUUSD : espérance ≈ 0 après frais, confirmé hors échantillon (−1 409 USD, 8 mois/8 négatifs).
5. Fade USTECH : 0 signal exécutable, la règle écrite s'annule elle-même (filtre EMA contre cascade).
6. R1/R2/R3 USTECH : négatives en dev, validation et test ; R2 et R3 sous le hasard conditionné.
7. R1 garde un signal brut positif (+0,068 R) mais sous le seuil de coûts réaliste (survie ≤ 1,5-3,4 bp) et négatif en 2026.
8. C1/C2/C3 calendrier : négatives partout, aucune au-dessus du 90e percentile du hasard, Bonferroni 112 sans appel.
9. Compteur final : 112 tests déclarés dans les campagnes préenregistrées ; chaque rejet est conservé au registre (718 entrées).
10. Suite rationnelle : des données nouvelles (export MT5, carnet CME, calendrier news) ou l'arrêt — pas un nouveau paramètre. Démo uniquement.
