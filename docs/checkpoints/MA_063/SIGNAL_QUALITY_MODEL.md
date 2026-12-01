# Axe E: Signal Quality Intelligence (prototype)
Sortie structuree: score logistique (AUC dev 0,68, test 0,59),
recommandations apprises sur les terciles dev du score. Sur
le test: ACCEPT (2 796) expectancy totale +0,0188, hard stops
0,32%; UNCERTAIN +0,0003; REJECT (4 936) -0,0101, hard stops
1,11%. Le prototype sait donc classer le risque relatif et
refuser — c'est la formalisation du selecteur MA-059, avec
les memes limites: novembre lu et relu, replays isoles
chevauchants, probabilites non calibrees en esperance
monetaire (le champ EXPECTED OUTCOME reste une expectancy de
classe, pas une prediction par trade). REGIME = tercile de
volatilite; CONFIDENCE = ecart au seuil, non calibre.