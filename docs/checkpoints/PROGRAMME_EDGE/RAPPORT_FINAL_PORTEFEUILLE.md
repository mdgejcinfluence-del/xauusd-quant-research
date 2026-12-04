# PORTEFEUILLE MULTI-MARCHÉS — RAPPORT FINAL (tests 115-117)
Spec figée `31eb5950` (registre 726). Inventaire : étape 0 séparée
(`INVENTAIRE_ETAPE0.md`) — 4 marchés utilisables (USTECH, US500,
DAX, USDJPY) ; XAUUSD/EURUSD exclus avant test pour trous ; or et
pétrole indisponibles. Aucun marché retiré après coup.

## Étape 1 — par marché × règle (coûts 2× : 6 bp/changement + swap 5 %/an)
| Sleeve | CAGR | Total | DD max | PF (épisodes) | Épisodes |
|---|---|---|---|---|---|
| USTECH A (MA200) | +9,9 % | +201 % | −23,7 % | 5,71 | 27 |
| USTECH B (Donchian 55) | −1,4 % | −15 % | −33,9 % | 0,88 | 52 |
| USTECH C (MA50>200) | +4,6 % | +69 % | −32,4 % | 1,79 | 79 |
| US500 A | +5,0 % | +76 % | −21,2 % | 2,95 | 29 |
| US500 B | −4,3 % | −40 % | −49,4 % | 0,56 | 55 |
| US500 C | +1,9 % | +24 % | −31,0 % | 1,44 | 84 |
| DAX A | +0,1 % | +1 % | −25,2 % | 1,14 | 39 |
| DAX B | −6,6 % | −53 % | −53,4 % | 0,37 | 52 |
| DAX C | −0,2 % | −2 % | −22,0 % | 1,08 | 70 |
| USDJPY A (long/short) | −10,1 % | −43 % | −45,3 % | n/a* | retournements directs |
| USDJPY B | −1,1 % | −6 % | −18,8 % | 0,79 | 22 |
| USDJPY C | −1,3 % | −7 % | −11,1 % | 0,63 | 17 |
*PF par épisodes non interprétable pour A-USDJPY (inversions
directes long/short sans passage à plat). Détail par année dans
`ptf_etape1.json`. **Avantage : A sur les indices US (et C,
modéré). Aucun avantage : B partout, tout USDJPY, DAX quasi nul.**

## Étape 2 — portefeuille
Poids inverse-vol (première moitié, figés). Version (i) « toutes
paires » : poids ~8,5-16 % par sleeve d'indices — **transparence :
les sleeves USDJPY reçoivent un poids nul par construction** (leur
vol est nulle sur la première moitié de la timeline commune qui
commence en 2012, USDJPY n'existant qu'à partir de 2022) ; elles ne
sont donc de fait pas dans le portefeuille, sans avoir été retirées
pour leurs résultats. Version (ii) « positives en première moitié »
= USTECH-A (46 %) + US500-A (54 %) seulement.
Corrélations par paires (total / pire fenêtre de DD première
moitié) : USTECH-US500 0,92 / 0,94 ; USTECH-DAX 0,66 / 0,80 ;
US500-DAX 0,74 / 0,82 ; USDJPY ≈ −0,12 à −0,15 contre les indices
(absent de la fenêtre 2015-2016). En drawdown, les indices se
resserrent vers 0,8-0,94 : la diversification indicielle s'évapore
quand on en a besoin. Positions simultanées (i) : 4,0 en moyenne,
max 9 ; exposition max 1,0 (avant levier). Pire jour première
moitié : (i) −2,6 % clôture / −3,5 % intrajournalier ; (ii) −5,0 % /
−5,2 % (mars 2020 concentré sur 2 sleeves corrélées).

## Étape 3 — challenge 63 jours (levier choisi en première moitié : 3×)
Première moitié : P max = 5,9 % (i) et 14,7 % (ii), toujours au
levier 3×. **Seconde moitié (lue une fois), levier 3× :**
| Version | P(réussite) | Échec DD | Échec jour | Délai | Bootstrap P | Trailing P |
|---|---|---|---|---|---|---|
| (i) toutes paires | 5,2 % | 4,9 % | 61,0 % | 28,9 % | 9,3 % | 5,2 % |
| (ii) positives H1 | **12,7 %** | 4,1 % | 71,3 % | 12,0 % | 15,6 % | 12,4 % |
Swaps (ii) : P = 12,9 % (3 %), 12,7 % (5 %), 12,4 % (7 %) →
seuil PRIX/Gain pour espérance positive ≈ 0,14. Références :
buy & hold P = 14,4 % (mieux que les deux versions !), hasard
conditionné P = 8,6 %. Stabilité ±20 % : A160 −2 %, A240 +17 %,
C-bas −12 %, C-haut +14 %, **B-bas +61 % ✗, B-haut +24 % ✗**
(hors bande, sur des P de toute façon insuffisantes).

## Étape 4 — arithmétique
| Portefeuille (levier 1) | Rendement annuel | Volatilité | Sharpe |
|---|---|---|---|
| (i) toutes paires | +0,7 % | 6,0 % | 0,15 |
| (ii) positives H1 | +5,3 % | 9,2 % | 0,61 |
Au levier 3×, la vol de (ii) passe à ~27,6 % : pour espérer +15 %
en 63 jours il faut une dérive de 60 %/an, soit un **Sharpe requis
de 2,17** (3,32 pour (i)) — contre 0,61 réalisé. L'écart est d'un
facteur ~3,5 : ce n'est pas un problème de levier, c'est un
problème de Sharpe. Monter le levier augmente autant la probabilité
d'échec journalier que celle de réussite (à levier 1×, P ≈ 0 %).

## Critère figé
P ≥ 40 % : **non** (max 12,7 %). Échecs jour < 10 % : **non**
(61-71 %). Stabilité : **non** (B-bas/B-haut hors bande). Espérance :
formellement positive seulement si PRIX/Gain < 0,14, sans effet
face aux autres conditions.

## Verdict
**REJETÉ — rien ne passe.** Meilleure P(réussite) trouvée : 14,7 %
(première moitié) / 12,7 % (seconde moitié), version (ii) au levier
3× — en dessous même du buy & hold dans le même simulateur
(14,4 %). Le portefeuille multi-règles n'améliore pas le profil de
challenge : les règles B et USDJPY diluent, les indices restent
corrélés à 0,9 en crise, et la limite journalière de 4 % (mesurée
en intrajournalier) tue ~2 fenêtres sur 3 bien avant le DD total.
Aucune règle, aucun marché, aucun levier n'a été choisi après la
seconde moitié. Démo uniquement ; projet clos.
