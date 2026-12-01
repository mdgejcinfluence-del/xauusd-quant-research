# MA-059 — Conclusion Cas B partiel (imitation: Cas C): le moteur sait quoi eviter, nous ne savons toujours pas detecter les entrees du trader
Deux questions etaient posees. La premiere est tranchee
gratuitement par l'audit: MA-058 etait deja seed-only —
detecter la premiere entree suffit comme cible, et ce sont nos
ajouts qui font la gestion. La seconde recoit une reponse en
deux moities. Detecter les entrees de TRADER_003 echoue: notre
univers d'occasions n'en couvre que 31% (le flux principal T3
entre hors de nos familles), et a univers donne, les features
ne les separent qu'a AUC 0,68 pour une precision de deux fois
le hasard. En revanche, selectionner les entrees que le moteur
gere sans queue fonctionne partiellement: l'intersection des
deux modeles divise les hard stops par deux et rend
l'expectancy totale par candidat positive (+0,0150 contre
+0,0003) sur le test — un signal reel, petit, mesure sur un
mois deja lu, qui ne vaut ni detecteur ni strategie.
La phrase finale du mandat reste donc notre boussole: notre
moteur sait gerer de bonnes entrees; apprendre a les
selectionner n'a progresse que sur le versant 'eviter le
pire', pas sur le versant 'retrouver le trader'. Ce qui manque
est une information d'entree absente des prix passes — etat du
flux source, contexte, ou regle que deux mois de ticks ne
revelent pas. Aucune rentabilite annoncee; aucun trading reel.