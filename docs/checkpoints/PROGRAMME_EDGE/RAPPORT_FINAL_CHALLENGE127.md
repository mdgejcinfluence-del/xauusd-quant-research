# CHALLENGE-127 — RAPPORT : CANDIDAT CHALLENGE RETENU (règlement type The5ers)
Spec `SPEC_CHALLENGE_127.json` SHA `e41810e4…`, préenregistrée registre
749 AVANT calcul. Règle ORB-125 INCHANGÉE (1 045 trades 2022-2026,
2 bp/trade, risque fixe 0,5 %/R). Fenêtres de départ = chaque jour de
trade (chevauchantes, déclarées). Pire jour de la série : −1,13 % —
la perte journalière des firmes (−3 à −5 %) n'est jamais approchée :
c'est le dimensionnement, pas la chance.

## Résultats
| Règlement simulé | Fenêtres terminées | Passées | Échec DD | P(passage) | Durée médiane |
|---|---|---|---|---|---|
| FTMO 2-Step (10 % puis 5 %, DD −10 %) | 783 | 758 | 25 | **96,8 %** | **13,2 mois** ✗ (>12) |
| The5ers-type (cible 10 %, DD −6 %, pause jour) | 900 | 799 | 101 | **88,8 %** | **7,5 mois** ✓ (92 % ≤ 12 mois) |

Critères figés : passage ≥ 40 % ET médiane ≤ 12 mois → **remplis par
le règlement type The5ers, pas par FTMO** (le double objectif 10+5 %
à risque 0,5 % est trop lent). Verdict officiel : **CANDIDAT CHALLENGE
RETENU** — ce qui signifie exactement : véhicule de challenge
plausible à confirmer en forward, PAS un edge validé.

## Pourquoi ça marche ici alors que tout mourait avant
Nos échecs précédents (tests 114-120) dimensionnaient pour la cible
(vol 30 %, levier 2,5-3×) → pire jour proche de −4 % → 61-82 % de
morts journalières. Ici : 1 trade/jour, stop structurel, risque réel
max ~1,1 %/jour. La perte journalière devient non contraignante et
seul le DD total joue — d'où 89-97 % de passages. C'est la leçon des
données firmes (71-79 % d'échecs = perte journalière) appliquée.

## Limites qui interdisent tout enthousiasme prématuré
1. **L'espérance d'ORB-125 n'est pas significative** (p = 0,035 au
   test 125, rejetée comme edge) : ces taux de passage reflètent la
   dérive positive 2022-2026 de l'échantillon. Un forward peut la
   contredire (2026 était déjà négative : −4,5 R).
2. Fenêtres **chevauchantes** : 1 045 départs ne sont pas 1 045
   essais indépendants ; les taux sont optimistes en précision.
3. Temps **illimité** : c'est lui qui fait les 96,8 % FTMO. Un compte
   réel coûte des frais et du temps (médiane 7,5 mois même ici).
4. Coûts modélisés (2 bp) : le spread HFM réel, toujours jamais reçu,
   peut dégrader l'espérance (à 5 bp elle tombe à ~0,01 R).
5. Règlements relus sur comparateurs publics (2026-11-13) : le
   programme The5ers réel (Hyper Growth) est un modèle à paliers de
   croissance, pas un challenge classique à payout — **à re-vérifier
   sur la page officielle, ainsi que prix, split et conditions de
   retrait, avant toute décision**. Aucun achat n'est recommandé par
   ce test ; le projet reste démo uniquement.
## Prochaine étape propre (si l'utilisateur décide)
Forward démo de 8 semaines minimum : exécuter ORB-125 en simulation
(règles du tableau The5ers-type : cible 10 %, DD −6 %, pause −3 %)
sur compte démo, journal quotidien, puis comparer expectancy réelle
vs +0,074 R attendu. Si le forward contredit, le candidat tombe —
sans avoir coûté un centime de challenge.
