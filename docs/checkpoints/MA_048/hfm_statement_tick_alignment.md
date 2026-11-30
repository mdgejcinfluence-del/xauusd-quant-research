# Alignement statement <-> ticks (etape B)
Meilleur offset: 0h (13,9% de prix a 0,05 USD dans +-2 s; autres
offsets <= 0,7%). Delta temps median: 36 ms. Mais l'accord prix
est mediocre: ouvertures |delta| median 0,18 USD, 72% dans un
spread (0,34); clotures decalees systematiquement d'environ
0,26 USD au-dela du prix executable. Causes plausibles, non
tranchees: horodatage statement a la seconde (le prix bouge
intra-seconde), flux XAUUSD exporte contre compte XAUUSDc,
convention de prix de cloture du statement. L'alignement
temporel est confirme a la seconde; l'identite de prix au tick
ne l'est pas.