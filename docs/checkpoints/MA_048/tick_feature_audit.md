# Features tick: positifs contre negatifs (etape D/E)
188/188 premieres entrees ont leurs features tick (avant l'instant
d'entree, sans look-ahead); 1 300 signaux candidats sans entree
reelle servent de negatifs. Medianes — positifs: spread 0,34;
rebond depuis l'extreme 5 min 2,27 USD; ret 180 s dans le sens
0,59 USD; 317 updates/60 s. Negatifs: spread 0,34; rebond 2,61;
ret 180 s 0,87; 410 updates/60 s. Aucune variable de microstructure
mesuree ne separe les vraies entrees des faux signaux: le spread
est constant, le rebond est meme plus fort chez les negatifs.
Seule la seconde d'entree difere (mediane 4 s chez les positifs)
mais elle reflete la convention d'horloge deja connue, pas un
filtre tradable identifie.