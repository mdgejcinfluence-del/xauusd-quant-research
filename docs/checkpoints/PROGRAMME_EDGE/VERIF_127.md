# VÉRIFICATIONS CHALLENGE-127 — ORB-125 figée, aucun réglage
Calculs `ci_tools/verif127.py`, résultats `verif127_resultats.json`.
Ces vérifications ne modifient ni la règle ni le verdict du test 125
(edge rejeté) ; elles mesurent ce que vaut le « candidat » du 127.

## 1. Définition exacte, différence avec R1, honnêteté de sélection
**ORB-125** (spec `SPEC_ORB_125.json`, SHA `1be26409…`) : USTECH 1min,
séance RTH ; range = haut/bas 9h30-9h59 ET ; jour sauté si le range
dépasse 1,5 % du prix ; entrée à la **clôture de la première barre
1min après 10h00** qui clôture au-delà du range (long si au-dessus,
short si en dessous) ; **stop = côté opposé du range** ; **aucune
cible** : sortie au stop ou à la clôture 15h59 ; 1 trade/jour ;
risque figé 0,5 %/trade ; coût principal 2 bp. Préenregistrée au
registre **séquence 742** (+ correction SHA 743), commit `dfe472b2`,
**avant** le calcul (résultats séquence 744).
**Différences avec R1 (rejetée, campagne R123)** : R1 utilisait des
barres 5min, un **filtre de tendance D1 EMA50** (direction imposée),
une entrée à l'ouverture de la barre suivante, une **cible 1,5R**,
une sortie 15h55, des fenêtres d'exclusion d'annonces, un découpage
dev/val/test. ORB-125 : 1min, aucun filtre, entrée à la clôture de
cassure, pas de cible (sortie temps), pas d'exclusion news, garde-fou
1,5 %, évaluation pleine période corrigée Bonferroni, conçue pour la
contrainte de perte journalière.
**A-t-elle été choisie après avoir vu des résultats ? OUI, en partie,
et c'est écrit dans sa spec** : la FAMILLE breakout a été choisie
après l'étude des gagnants (registre 741) et après nos échecs en
réversion — donc après avoir vu que les rebonds perdaient chez nous.
En revanche, ses paramètres (30 min, stop opposé, sortie clôture)
sont les standards publiés, pas des valeurs ajustées sur nos données,
et la règle exacte n'avait jamais été calculée avant le 742. Le test
125 reste donc un test honnête de la règle, mais pas une découverte
aveugle : c'est pour cela qu'il a été rejeté au seuil Bonferroni et
qu'aucun verdict ultérieur ne le « valide ».

## 2. Baseline hasard (règlement Hyper Growth : cible 10 %, DD −6 % statique, pause −3 %, temps illimité)
Méthode : mêmes 1 045 jours, même heure d'entrée, même prix, même
distance de stop, même règle de sortie (stop ou clôture) — **direction
tirée au hasard** (pile ou face), coût 2 bp, risque 0,5 %, 1 000
séries, départs espacés de 63 jours. Un bug de stop sur les
directions inversées a été détecté et corrigé avant publication
des chiffres ci-dessous.
- **P(passage) hasard = 21,0 %** (dispersion entre séries : p5 0 %,
  p95 54,6 %) ; durée médiane quand ça passe : 128 jours.
- ORB-125 réelle : 88,8 % / 158 jours.
Décomposition des 88,8 points (avec la grille de sensibilité §3,
cas « espérance ramenée à 0, même trajectoire » = 43,7 %) :
- ~**21 points** : la structure seule (barrières +10 %/−6 %, temps
  illimité, mécanique stop/clôture) — un pile ou face y passe 1 fois
  sur 5, sans aucun avantage ;
- ~**23 points** : la trajectoire particulière 2022-2026 (les bonnes
  périodes enchaînées dans le bon ordre : même espérance globale
  nulle, mais des fenêtres bien placées passent) ;
- ~**45 points** : l'espérance positive mesurée (+0,074 R) elle-même.
Donc **environ la moitié du 88,8 % ne vient pas de l'avantage** :
elle vient du temps illimité et de la période. Et l'avantage lui-même
n'est pas significatif (p = 0,035, §4).

## 3. Sensibilité (règlement The5ers-type, départ chaque jour, risque 0,5 %)
| Coût | Espérance | P(passe) | P(échec DD 6 %) | Durée médiane |
|---|---|---|---|---|
| 2 bp ×1 | +0,074 R | 88,8 % | 11,2 % | 158 j |
| 2 bp ×0,5 | +0,037 R | 80,5 % | 19,5 % | 231 j |
| 2 bp ×0 | 0,000 R | 43,7 % | 56,3 % | 380 j |
| 3 bp ×1 | +0,053 R | 85,2 % | 14,8 % | 202 j |
| 3 bp ×0,5 | +0,026 R | 73,3 % | 26,7 % | 281 j |
| 3 bp ×0 | 0 | 42,6 % | 57,4 % | 417 j |
| 4 bp ×1 | +0,032 R | 77,3 % | 22,7 % | 271 j |
| 4 bp ×0,5 | +0,016 R | 61,9 % | 38,1 % | 341 j |
| 4 bp ×0 | 0 | 41,0 % | 59,0 % | 462 j |
| 5 bp ×1 | +0,010 R | 54,9 % | 45,1 % | 373 j |
| 5 bp ×0,5 | +0,005 R | 48,4 % | 51,6 % | 432 j |
| 5 bp ×0 | 0 | 37,0 % | 63,0 % | 479 j |
| 6 bp ×1 | −0,011 R | 10,9 % | 89,1 % | 245 j |
| 6 bp ×0,5 | −0,005 R | 21,6 % | 78,4 % | 268 j |
| 6 bp ×0 | 0 | 33,7 % | 66,3 % | 461 j |

Lecture : le candidat tient jusqu'à ~4 bp de coût réel ; à 5 bp il
devient pile ou face ; à 6 bp il s'effondre. **Le coût réel de la
prop firm est LA variable décisive** — d'où le protocole forward §5.
(Anomalie apparente à 6 bp : ×0,5 « passe » plus que ×1 car ×1 y a
une espérance négative, pire que zéro.)

## 4. Puissance
Écart-type d'un trade : 1,317 R ; effet mesuré : d = 0,056 (minuscule).
- Pour distinguer +0,074 R de 0 à alpha 5 % unilatéral, puissance
  80 % : **≈ 1 960 trades** (~7,5 ans au rythme d'1/jour).
- Au seuil Bonferroni du projet (0,05/127) : **≈ 5 590 trades**.
- Un forward de 8 semaines ≈ 40 trades : effet détectable ≈ 0,52 R,
  demi-intervalle de confiance ±0,41 R. Il ne pourra **rien conclure
  sur l'avantage** (attendu 0,074 R, sept fois plus petit que le
  bruit mesurable). Il sert uniquement à mesurer l'exécution et les
  coûts réels — c'est exactement son rôle au §5.

## 5. Protocole forward démo : voir FORWARD_ORB125/PROTOCOLE_FORWARD.md
Critères d'exécution figés d'avance, critère d'arrêt : coût réel
moyen > 3 bp ou écart d'exécution anormal. EA : voir protocole
(autorisation à vérifier dans les règles officielles de la firme ;
exécution sur le MT5 démo de l'utilisateur, aucun émulateur ici).

## 6. Calcul économique (en attente de vos 3 paramètres)
Formule figée, par tentative :
**EV = P × (partage × profit retiré si succès) − prix du challenge**
avec profit retiré de référence = cible du compte financé selon le
programme (à définir avec vos paramètres). Trois scénarios imposés :
P_hasard = 21,0 % ; P_backtest = 88,8 % ; P_prudente = 44,4 %
(moitié de la simulée). Dès que vous donnez prix, taille et partage,
le tableau est calculé tel quel — aucun paramètre ne sera ajusté.
Il faudra y ajouter, en honnêteté : le temps (médiane simulée
7,5 mois) et le fait que passer ≠ être payé durablement (étude
registre 741 : la plupart des comptes meurent avant le 2e payout).
