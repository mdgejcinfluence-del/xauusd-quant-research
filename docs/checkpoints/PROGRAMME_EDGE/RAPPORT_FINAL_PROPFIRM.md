# PROPFIRM-114 — MA200 AU SIMULATEUR DE CHALLENGE (test n°114)
Spec figée `770471d8` (registre 721-722). Règle du test 113 inchangée.
Données : USTECH/USA500 2012-01→2026-08 sans mois manquant ; DAX
absent à la source avant 2013-10 (présent ensuite). ~210 jours de
bourse réels/an (jours épars perdus au throttling, non interpolés).
Corrélations (rendements quotidiens) : USTECH-US500 0,92-0,93 ;
USTECH-DAX 0,78 (moitié 1) / 0,62 (moitié 2) ; US500-DAX 0,75-0,78 —
les 3 indices sont fortement corrélés : la « diversification » du
portefeuille EQ3 est faible, et elle se voit dans les résultats.

## Choix de la vol cible (première moitié uniquement, swap 5 %, 2 bp)
EQ3, fenêtres DD statique — P(réussite) / échecs journaliers :
| Vol cible | 10 % | 15 % | 20 % | 25 % | 30 % |
|---|---|---|---|---|---|
| P(réussite) | 1,9 % | 9,0 % | 13,1 % | 12,8 % | **14,4 %** |
| Échec jour 4 % | 7,9 % | 30,0 % | 42,2 % | 53,4 % | 62,1 % |
Vol choisie selon la règle figée (P max) : **30 %**. P maximale
trouvée sur la première moitié, tous portefeuilles et vols : 14,4 %.

## Seconde moitié (lue une fois) — vol 30 %, fenêtres DD statique
| Portefeuille | Swap 3 % | Swap 5 % | Swap 7 % | Échec jour (5 %) | Échec DD | Délai |
|---|---|---|---|---|---|---|
| EQ3 (3 indices) | 21,7 % | 21,4 % | 20,3 % | **60,7 %** | 10,1 % | 7,9 % |
| USTECH seul | 23,8 % | 22,8 % | 22,2 % | 65,2 % | — | — |
| US500 seul | 16,4 % | 15,3 % | 14,4 % | 71,5 % | — | — |
| DAX seul | 10,6 % | 10,1 % | 9,9 % | 73,5 % | — | — |
DD trailing (EQ3, swap 5 %) : P = 18,1 %. Bootstrap blocs 10 j
(EQ3, swap 5 %) : P = 21,6 % (statique), 19,2 % (trailing). Durée
médiane des fenêtres conclues : 23 jours. Coûts 6 bp : P = 21,3 %
(quasi inchangé). Stabilité MA150/MA250 (EQ3) : P = 21,2 % / 22,5 %
(à ±20 % de la MA200 : stable, mais à un niveau insuffisant).
Références même simulateur : buy & hold P = 15,6 % (échec jour
26,5 %) ; hasard conditionné (poids permutés) P = 18,9 % (échec
jour 69,1 %). La règle fait mieux que les deux références — et
reste très loin du seuil.

## Pourquoi ça casse : la perte journalière, pas le DD total
À vol cible 30 %, le levier effectif (min(2 ; 30 %/vol20)) dépasse
souvent 1,5 sur des indices dont le plus bas intrajournalier perd
régulièrement plus de 2,5 % : la limite de −4 %/jour est touchée
dans ~61 % des fenêtres avant tout le reste. À vol 10 %, la limite
journalière tient (7,9 %) mais +15 % en 84 jours devient presque
impossible (P = 1,9 %). Aucune vol de la grille ne réconcilie les
deux contraintes : c'est structurel pour une règle lente long-only
sans mécanisme intrajournalier.

## Calcul économique (paramètres ouverts, en attente de vos chiffres)
E(tentative) = P × (PART × 15 % × CAPITAL) − (1 − P) × PRIX.
Avec P = 20,3 % (swap 7 %, le plus dur) : E > 0 seulement si
PRIX / (PART × 0,15 × CAPITAL) < 0,26. Autrement dit, même en
ignorant le critère de probabilité, le prix du challenge devrait
être inférieur à ~26 % du gain espéré en cas de réussite. Dès que
vous donnez PRIX, CAPITAL et PART, la formule donne le signe sans
nouveau calcul.

## Critère figé, point par point (seconde moitié, vol choisie)
| Condition | Seuil | Réalisé | Statut |
|---|---|---|---|
| P(réussite) DD statique et trailing | ≥ 50 % | 21,4 % / 18,1 % | ✗ |
| Échecs perte journalière | < 10 % | 60,7 % | ✗ |
| Espérance positive swaps 3/5/7 % | oui | seulement si PRIX/Gain < 0,26-0,28 | ✗ au sens du critère (P insuffisante) |
| Stabilité MA150/250 sur P | ±20 % | −0,8 % / +5,4 % | ✓ |

## Verdict
**REJETÉE.** P(réussite) maximale constatée : 14,4 % (première
moitié) et 21,7 % (seconde moitié, EQ3 swap 3 %) — jamais proche
de 50 %, avec ~61 % d'échecs par perte journalière contre < 10 %
exigés. La règle MA200 reste un filtre de risque actions crédible
sur le long terme (test 113), mais elle ne peut pas valider un
challenge +15 %/4 mois à DD journalier 4 % : la contrainte qui la
tue est la perte journalière intrajournalière, pas le drawdown
total. Aucune vol n'a été rechoisie après la seconde moitié,
aucune modification de règle. Démo uniquement ; projet clos.
