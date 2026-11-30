# Comparaison des triggers (stateful_trigger_results.csv)
Baseline MA-043/045: recall 0,766, 1 418 faux, ratio 8,39.
Retournement MA-044/045: recall 0,628, 506 faux (-64,3%), erreur
118 s, ratio 3,21 — reste le meilleur compromis.
Machine d'etat (4 parametrisations sobres): recall 0,52-0,68,
faux signaux 1 144-1 642 (reduction -16% a +19% seulement),
ratio 6,5-9,3, erreur 152-259 s. Le recall d'octobre s'ameliore
(0,719) uniquement parce que la machine declenche beaucoup plus
souvent: ce n'est pas de la selectivite. Raisons: en M1, les
excursions au-dela des seuils sont frequentes et le reset
(|z|<0,4 + cooldown) rearme vite; sans duree de vie de panier
couplee a l'etat (le flux T simule est inconnu), le verrouillage
ne reproduit pas la rarete reelle des paniers. Criteres du
mandat: aucun atteint (recall >=0,70 ET FP -70% ET ratio
<=1,75). Candidat v2 REJETE; la configuration MA-045 est conservee.