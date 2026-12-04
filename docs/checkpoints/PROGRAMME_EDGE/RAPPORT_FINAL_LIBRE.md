# LIBRE-119 — LA STRATÉGIE DE L'AGENT, TESTÉE UNE FOIS
Spec `eb3cff04` (registre 731), avis de l'agent préenregistré AVANT
le calcul : « aucune stratégie prix-seulement n'approchera 50 % ;
A+B est le candidat le moins mauvais ». Cet avis s'est révélé exact.

## La stratégie (aucun paramètre nouveau)
A : MA200 D1 long/plat, vol cible 15 % (tests 113/118, inchangé).
B : RSI(2)<10 en tendance haussière, stop 3 ATR, risque 0,5 %/trade
(test 118, inchangé). Combinaison A+B quotidienne, levier unique
choisi sur la première moitié parmi {1 ; 1,5 ; 2 ; 2,5 ; 3}.

## Choix du levier (première moitié, fenêtres 63 j, DD statique)
| Levier | 1× | 1,5× | 2× | 2,5× | 3× |
|---|---|---|---|---|---|
| P(réussite) | 0,3 % | 6,3 % | 9,5 % | **11,5 %** | 11,4 % |
| Échec jour | 18,6 % | 32,4 % | 58,7 % | 61,8 % | 73,7 % |
Levier choisi : **2,5×** (règle figée : P max, départage faible).

## Seconde moitié (évaluation unique, levier 2,5×)
| Mesure | Résultat |
|---|---|
| P(réussite) fenêtres, DD statique | **10,4 %** |
| P(réussite) fenêtres, DD trailing | 9,0 % |
| P(réussite) bootstrap 5 000 blocs | 14,0 % |
| Échecs DD total | 4,0 % |
| **Échecs perte journalière** | **72,9 %** |
| Délai dépassé | 12,7 % |
| Durée médiane des fenêtres conclues | 12 jours |
| Référence buy & hold, même simulateur/levier | **16,0 %** (mieux que ma stratégie) |
| Seuil PRIX/Gain pour espérance positive | < 0,12 |

## Verdict, sans détour
**Ma propre stratégie échoue, et elle fait moins bien que le buy
& hold dans le même simulateur (10,4 % contre 16,0 %).** Le critère
« candidat sérieux » (P ≥ 40 %, échecs jour < 10 %) est manqué d'un
facteur 4 sur la probabilité et d'un facteur 7 sur les échecs
journaliers. Le mécanisme est le même que dans les tests 114-118 :
au levier où +15 % en 63 jours devient atteignable, la limite de
−4 % intrajournalière se déclenche dans ~73 % des fenêtres, en
médiane dès le 12e jour. Ce n'est ni un bug ni un mauvais paramètre :
c'est l'arithmétique d'un Sharpe ~0,55 face à un Sharpe requis ~2,2.

Conclusion définitive de l'agent, en autonomie : avec les données
prix-seulement disponibles et les familles de règles testées
(119 tests déclarés), **ce profil de challenge (+15 % / 3 mois /
DD 8 % / jour 4 %) n'est pas validable**, et je ne formulerai pas
de 120e variante en prétendant le contraire. Les voies qui
changeraient réellement la donne sont hors de ces données :
exécution intrajournalière avec stops intrabarres fins (données
tick + moteur intraday, pas du D1), flux d'ordres/news, ou un
objectif de challenge différent (plus long, ou DD journalier
mesuré à la clôture). Aucun argent réel ne doit être engagé sur
la base de ces travaux. Démo uniquement.
