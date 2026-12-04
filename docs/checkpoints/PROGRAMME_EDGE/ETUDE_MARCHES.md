# ÉTUDE DES MARCHÉS — descriptive, exploratoire (aucun test de stratégie)
Données : D1 2012/2013→2026-08 (USTECH, US500, DAX), USDJPY 2022→2026,
intrajournalier 1min USTECH et USDJPY 2022→2026. Tout ce qui suit décrit
le passé ; toute stratégie inspirée devra être préenregistrée comme
nouveau test. Les effets « intéressants » noyés dans des centaines de
statistiques doivent être traités comme du bruit potentiel.

## 1. Vue d'ensemble
| Marché | Période | Total | Vol ann. | Skew | Kurtosis | % jours ↑ | DD max | Temps > MA200 | Autocorr J1 | VR(20) |
|---|---|---|---|---|---|---|---|---|---|---|
| USTECH | 2012→2026 | +1 106 % | 21,7 % | +0,05 | 5,6 | 55,2 % | −35 % | 84,6 % | −0,04 | 0,81 |
| US500 | 2012→2026 | +485 % | 18,7 % | −0,34 | **20,7** | 55,3 % | −32 % | 84,3 % | −0,10 | 0,72 |
| DAX | 2013→2026 | +209 % | 20,3 % | −0,43 | 7,9 | 54,3 % | −42 % | 71,7 % | −0,00 | 0,96 |
| USDJPY | 2022→2026 | +39 % | 9,9 % | −1,04 | 6,5 | 51,3 % | −15 % | 65,8 % | −0,03 | 1,00 |

Lecture : les indices sont des machines à prime de risque (55 % de
jours haussiers, régimes au-dessus de MA200 de 47 à 86 jours en
moyenne), avec des queues épaisses (US500 : kurtosis 20 — le
−15,1 % du 2020-03-12 existe). VR(20) < 1 sur les indices US (0,72-0,81) :
légère **réversion à l'horizon 2-4 semaines** ; autocorrélation J1
négative faible (−0,04 à −0,10) : micro-réversion quotidienne.
USDJPY : marche quasi aléatoire (VR = 1,00), skew très négatif
(chutes brutales du yen = envolées USDJPY interrompues par des
retournements violents, ex. −4,5 % le 2022-11-11).

## 2. Par marché

### USTECH (Nasdaq-100)
Le plus haussier (+168,6 % sur 2023-2026, pire DD −35 %), vol la plus
élevée des indices (21,7 %, 34,9 % en 2022). Régimes haussiers longs
(86 j en moyenne au-dessus de MA200). **Fait intraday majeur
(2022-2026) : la totalité du gain cumulé vient hors séance cash —
avant 9h30 : +103,6 % cumulés ; séance 9h30-16h : −25,4 % ; après
16h : −19,3 %** (rendements log). La volatilité se concentre à
8h-10h ET (données + ouverture) et 18h-20h ET (réouverture futures).
C'est un marché qui « monte la nuit et souffle le jour » sur cette
période : toutes nos stratégies D1 close-to-close capturaient donc,
sans le savoir, surtout la jambe nocturne. Après un jour à −2 %
(177 cas) : +0,25 % en moyenne sur 3 jours (réversion douce) ; après
RSI2<10 en tendance : +0,55 % à 5 jours contre +0,46 % inconditionnel
(faible valeur ajoutée du signal, cohérent avec le moteur B à peine
positif sur cet indice : +0,022R).

### US500 (S&P 500)
Même famille, queues plus extrêmes (kurtosis 20,7 ; trois pires jours
tous en mars 2020). C'est ici que le signal RSI2 en tendance est le
plus net descriptivement : **+0,90 % à 5 jours après RSI2<10 et
close>MA200 (183 cas) contre +0,33 % inconditionnel** — exactement
pourquoi le moteur B y était le meilleur (+0,156R, PF 2,05).
Réversion J1 la plus forte (−0,10) et VR(20) la plus basse (0,72) :
le marché le plus « élastique » à court terme. Lundi le plus faible
des trois indices en relatif mais tous positifs le lundi (bruit
probable, à ne pas exploiter sans préenregistrement).

### DAX
Le parent pauvre : +209 % en 13 ans, DD le plus profond (−42 %),
seulement 71,7 % du temps au-dessus de MA200, régimes courts (47 j).
Vol européenne élevée (pics 8h ET dans nos données USDJPY/DAX =
ouverture européenne). Aucun signal de réversion descriptif
(RSI2 en tendance : +0,22 % contre +0,24 % inconditionnel = rien),
autocorrélation positive en 2020-2021 (+0,14, tendance de crise).
Lead-lag : le DAX ne mène pas les US du lendemain (|corr| ≤ 0,06) ;
la corrélation contemporaine avec US500 est 0,74 et monte à 0,82 en
drawdown. **Marché à éviter pour les règles de réversion ; tendance
lente seulement, et elle y est médiocre (test 115 : CAGR +0,1 %).**

### USDJPY
Quasi-marche aléatoire en quotidien (VR 1,00, autocorrélations ~0),
vol faible (9,9 %) mais skew −1,04 : la tendance longue 2022-2024
(BoJ vs Fed) ponctuée d'inversions brutales. Intraday : volatilité
concentrée à 19h-21h ET (matin tokyo, 36 % de la variance) et 8h ET
(Europe). Après RSI2<10 en « tendance » : −0,18 % à 5 jours (le
contraire des indices) — cohérent avec l'échec de tout ce qu'on y a
testé (A long/short −43 %, TSMOM −31 %). **Aucune famille testée n'y
a d'avantage ; le marché sert surtout de diversifiant (corrélation
−0,12/−0,15 avec les indices), pas de source de rendement.**

## 3. Relations entre marchés
Corrélations contemporaines : USTECH-US500 0,92 ; indices-DAX
0,66-0,74 ; USDJPY ≈ −0,13. Aucun lead-lag quotidien exploitable
(tous |ρ| ≤ 0,07 au lendemain). En drawdown, les indices convergent
vers 0,8-0,94 : la diversification intra-indices est illusoire en
crise (déjà payé au test 115).

## 4. Ce que l'étude suggère — comme HYPOTHÈSES à préenregistrer, pas comme conclusions
1. **Jambe nocturne des indices US** : le fait le plus fort de
   l'étude (+104 % cumulés hors séance contre −25 % en séance,
   2022-2026). Stratégie adaptée au marché : exposition ciblée sur
   la fenêtre hors-séance plutôt que close-to-close. À préenregistrer
   avec coûts d'ouverture/fermeture quotidiens (qui peuvent manger
   l'effet : 2 changements de position par jour).
2. **Réversion courte uniquement sur US500** (et faiblement USTECH),
   jamais sur DAX ni USDJPY : déjà testée (moteur B) — l'étude
   confirme pourquoi US500 y dominait. Ne pas relancer sans données
   nouvelles.
3. **Tendance lente sur indices US uniquement**, en acceptant que
   l'essentiel du rendement est nocturne ; le DAX y est médiocre et
   USDJPY destructeur en long/short.
4. **USDJPY : rôle de couverture/diversification** (corrélation
   négative faible), pas de moteur de rendement — toute stratégie
   de tendance y a perdu.
Limites honnêtes : période dominée par un marché haussier techno
(2023-2026 = +169 % USTECH) ; l'effet nocturne est mesuré sur
2022-2026 seulement ; les statistiques descriptives ne corrigent
pas le nombre de regards portés aux données. La prochaine étape
rationnelle, si vous le décidez : préenregistrer l'hypothèse 1
(une seule, bornée) — ou s'arrêter là.
