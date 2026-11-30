# Meta-Labeling — design
Modele primaire = generateur d'evenements (Event Universe); il ne
predis pas, il propose des candidats avec un sens. Modele
secondaire = accept / reject / abstain sur les evenements, sans
jamais changer le sens propose. Cible: le label triple-barriere
(+1/-1/0) et, en regression auxiliaire, net_pnl. Seuil de decision
choisi sur l'expectancy nette attendue (pas l'accuracy): un
filtre qui rejette 90% des evenements en gardant une expectancy
positive vaut mieux qu'un classifieur 'juste' a expectancy nulle.
Modeles autorises etape 1: baseline par regles (quantiles),
regression logistique regularisee, arbre de profondeur <= 3 en
diagnostic. Forets/boosting interdits tant que l'echantillon
effectif n'est pas mesure. Sizing desactive (poids binaires
0/1) tant que le filtre n'a pas passe les criteres d'acceptation
sur donnees prospectives. Avertissement central (revue question 1):
avec des primaires a expectancy negative partout, le filtre
devra prouver qu'il trouve une poche reelle et non un artefact
de selection — d'ou PBO/DSR obligatoires et validation prospective.