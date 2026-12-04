# edge_finder — PHASE 2 : AUTO-VALIDATION (avant tout usage)
Compteur bac à sable (le compteur réel 127 n'a pas été touché),
seuil Bonferroni figé à 0,05/127 pour toute la validation.
Aucune lecture du segment scellé. Script :
`ci_tools/edge_finder/phase2_validation.py`.

## (a) Puissance — edges synthétiques connus (R ~ N(effet, 1), 40 trades/an)
| Données | +0,05 R | +0,1 R | +0,2 R |
|---|---|---|---|
| 2 ans (80 trades) | 0 % | 0 % | 0 % |
| 5 ans (200) | 0 % | 0 % | 5,5 % |
| 10 ans (400) | 0 % | 2,5 % | 30,5 % |
| 20 ans (800) | 0 % | 6,5 % | **91,5 %** |
Verdict (a) : l'outil est **fiable mais très peu puissant** sur des
trades à écart-type 1R : il ne détecte de façon fiable que les
effets ≥ **+0,2 R avec ~20 ans de trades**. Les effets de la taille
de tout ce que nous avons mesuré (+0,07 à +0,14 R) sont **sous son
seuil de détection** au compteur actuel — conséquence directe du
seuil Bonferroni hérité (127 tests) + DSR > 0,95. Ce n'est pas un
bug : c'est le prix de 127 tests déjà consommés. (Pour des signaux
en position quotidienne, n = jours et non trades : la puissance
est meilleure, voir MA200 ci-dessous.)

## (b) Faux positifs — prix permutés par blocs (20 j), bibliothèque entière, 1 000 répétitions
| Signal | Faux « SURVIT » |
|---|---|
| TEND_MA200 / MOM_TSMOM252 / REV_RSI2_TEND / REV_Z20 / VOL_BREAKOUT20 | 0,0 % chacun |
| **Famille (au moins un)** | **0,0 % — IC95 [0,0 % ; 0,38 %]** |
Verdict (b) : **PASS** — très en dessous du plafond de 5 %. L'outil
ne « trouve » pas d'edges dans du bruit permuté.

## (c) Fuite
- Par construction : l'évaluateur exécute toute position décalée
  d'une barre ; le pipeline **refuse** désormais tout signal qui
  échoue au test de troncature (positions identiques sur données
  tronquées à 50/70/90 %). Ajout de construction fait en Phase 2,
  AVANT le rejeu (d) — pas un réglage sur résultats.
- Signal piège (utilise le rendement du lendemain) : **détecté
  et refusé**. Les 5 signaux applicables de la bibliothèque :
  tous propres.

## (d) Rejeu des verdicts connus (non probant, déclaré tel quel)
| Cas connu | Verdict de l'outil | Attendu |
|---|---|---|
| ORB-125 (1 045 trades, +0,074R) | REJETÉ | rejeté ✓ |
| FIBO-126 (194 trades, +0,139R) | REJETÉ | rejeté ✓ |
| Moteur B RSI2 (262 trades) | REJETÉ | rejeté ✓ |
| Fade USTECH (0 signal) | INSUFFISANT | rejeté ✓ |
| MA200 USTECH (D1, 2 956 j, Sharpe 0,99, p=0,00034) | **NON CONCLUANT** (DSR 0,78) | non concluant accepté |
| MA200 US500 (Sharpe 0,80, p=0,0032) | **NON CONCLUANT** (DSR 0,54) | idem |
L'outil n'a été réglé en rien après avoir vu ces verdicts (seul
ajout : le détecteur de fuite, de construction). Ce rejeu n'est
**pas** compté comme preuve de validité : il montre seulement que
l'outil ne contredit pas l'historique du projet, et qu'il classe
la MA200 exactement là où le bilan l'avait mise — intéressante,
non prouvée après 127 tests.

## Verdict sur l'outil : UTILISABLE AVEC LIMITES
1. Spécificité excellente (0 % de faux positifs, IC95 ≤ 0,38 %) :
   quand il dit SURVIT, ce n'est presque jamais du bruit permuté.
2. Puissance faible pour les petits effets en trades : fiable
   seulement ≥ +0,2 R avec de longues séries, ou pour des signaux
   quotidiens avec des milliers de jours. Tout effet réel de
   +0,05-0,1 R lui échappera ou demandera le verrou + du forward.
3. Anti-fuite effectif (construction + troncature + piège refusé).
4. Le compteur hérité (127) est un handicap permanent et assumé :
   chaque nouvel usage doit viser des effets gros, des données
   vierges longues, ou accepter le verdict INSUFFISANT.
