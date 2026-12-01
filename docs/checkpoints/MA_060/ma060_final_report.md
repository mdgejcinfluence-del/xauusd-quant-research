# MA-060 — Verdict Cas B (elements C, limite D): la couverture progresse, l'avantage ne suit pas, la datation exacte plafonne
Pourquoi 68,6% des seeds echappaient a l'univers? Parce que
le trader entre dans un etat d'excursion durable a des
instants decales de 1 a 3 minutes par rapport a nos
evenements, sans signature d'etat differente des entrees que
nous couvrons. Une representation par etat (DENSE_EXCURSION)
fait passer la couverture de 31% a 50% (dev) et 60% (test) —
mais ses candidats sont economiquement negatifs seuls, et
atteindre 90% exigerait de proposer presque chaque minute
d'excursion, c'est-a-dire abolir la notion d'evenement. Le
selecteur MA-059, reexamine sans toucher ses parametres,
garde un signal reel sur le test (intersection: +0,0150 par
candidat, IC excluant zero, hard stops divises par deux,
stress survecu) mais fragile: il s'effondre a seuil 0,3 et
s'inverse a 0,7, sur un mois deja lu. Il reduit les mauvaises
decisions (Cas C) sans retrouver les entrees du trader.
Reponse a la question finale: notre capacite a reconnaitre
les opportunites du trader plafonne, avec les prix passes,
autour de la moitie des cas; l'autre moitie semble datee par
une information absente des donnees. Progresser encore
exigerait des donnees nouvelles (prospectives scellees, ou
contexte du flux), pas une famille de plus. Aucune
rentabilite annoncee; aucun trading reel.