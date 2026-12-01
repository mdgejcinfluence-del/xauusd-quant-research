# Mesure de couverture de la nouvelle representation (Axe B, suite)
v2: dev 32,0% / test 30,8%. v3 (+DENSE): dev 49,5% / test
60,4%. Le gain est plus fort en test qu'en dev, ce qui exclut
une simple memorisation des seeds dev. Mais les candidats
DENSE eux-memes sont economiquement negatifs en PnL total
(dev -0,0059, test -0,0140 par candidat, 19-23 hard stops):
densifier couvre davantage d'entrees du trader en proposant
surtout des entrees que le moteur gere mal. Couverture et
qualite se degradent ensemble — le compromis est mesure, pas
resolu.