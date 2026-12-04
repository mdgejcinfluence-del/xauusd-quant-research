# ORB-125 — RAPPORT FINAL : REJETÉE
Spec `SPEC_ORB_125.json` SHA `1be26409…`, préenregistrée registre 742
(+ correction 743) AVANT calcul. USTECH, range 9h30-9h59 ET, première
clôture après 10h au-delà du range, stop côté opposé, sortie stop ou
15h59, 1 trade/jour, risque nominal 0,5 %/trade. 1 045 trades,
2022-2026. Aucun paramètre réglé.

## Résultats
| Coût aller-retour | Espérance | Total | PF | Win % | Sharpe (risque 0,5 %) | DD compte | p |
|---|---|---|---|---|---|---|---|
| 0 bp | +0,116 R | +121,7 R | 1,25 | 48,1 % | 1,17 | −9,4 % | 0,0022 |
| **2 bp (principal)** | **+0,074 R** | **+77,3 R** | **1,15** | **47,0 %** | **0,75** | **−10,2 %** | **0,0349** |
| 5 bp | +0,010 R | +10,8 R | 1,02 | 45,9 % | 0,10 | −11,4 % | 0,400 |
| 10 bp | −0,096 R | −100,1 R | 0,84 | 43,2 % | −0,97 | −42,8 % | — |

Par année à 2 bp (en R) : 2022 +14,9 ; 2023 +23,2 ; 2024 +26,9 ;
2025 +16,8 ; **2026 −4,5** (4/5 positives, aucune année catastrophique
— profil très différent de nos campagnes précédentes). Par direction :
shorts +59,5 R (espérance +0,148 R, p=0,021), longs +17,9 R
(+0,028 R, p=0,28) : l'essentiel vient des cassures baissières, ce qui
surprend sur un indice haussier et sent l'artefact de période.
Sorties : 647 à la clôture, 398 au stop.

## Deux problèmes, un verdict
1. **Significativité** : p = 0,0349, très loin des 0,0004 exigés après
   125 tests. Et l'effet est fragile aux coûts : à 5 bp/trade
   (plausible en CFD), l'espérance est +0,010 R ≈ zéro. Même maladie
   qu'OVERNIGHT-124 : un vrai petit effet brut, mangé par les coûts
   et indistinguable du hasard après multiplicité.
2. **Défaut de conception révélé par les chiffres** : le pire jour au
   risque « 0,5 % » est −1,13 %. L'entrée se fait à la clôture AU-DELÀ
   du range, donc la distance réelle entrée→stop dépasse la largeur
   du range (1R nominal) : le risque par trade doit être dimensionné
   sur la distance entrée-stop, pas sur le range. La promesse
   « perte journalière bornée par construction » n'est donc tenue
   qu'à un facteur ~2 près. Consigné pour toute piste future.

## Verdict : REJETÉE (critère figé, sans assouplissement)
6 critères sur 7 passent, la significativité échoue, la robustesse
aux coûts aussi. C'est néanmoins, avec le moteur B (test 118), le
profil le moins mauvais du projet : positif 4 ans sur 5, DD compte
−10 % à risque 0,5 %, pire jour contenu. Aucune variante autorisée
(ni range 15/60 min, ni long-seul, ni short-seul — ce serait de la
suroptimisation sur ces mêmes données). Si une donnée NOUVELLE
arrivait (spread réel HFM durablement ≤ 2 bp, ou forward démo), un
nouveau préenregistrement pourrait se justifier ; pas avant.
