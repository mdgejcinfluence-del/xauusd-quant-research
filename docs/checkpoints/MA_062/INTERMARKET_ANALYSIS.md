# Analyse intermarche (Axe D)
Features point-in-time aux instants candidats: retours
USDJPY et XAGUSD 15/60 min, divergence XAU contre USDJPY.
Resultat (Axe E): ajoutees au contexte de volatilite, elles
n'ameliorent pas la discrimination hors echantillon — AUC
test 0,673 avec intermarche contre 0,711 sans (dev: 0,798
contre 0,783: le gain en echantillon s'inverse dehors, forme
classique du surapprentissage sur 34 positifs). Sur cette
fenetre et a cette granularite, le dollar et l'argent ne
contiennent pas l'instant d'entree du trader; cela ne prouve
rien sur d'autres periodes ni sur les rendements obligataires
(non collectes). Correlation n'aurait de toute facon pas valu
prediction: seul l'apport hors echantillon etait juge.