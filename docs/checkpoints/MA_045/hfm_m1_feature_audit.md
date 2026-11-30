# Features des 188 premieres entrees (derniere bougie cloturee, anti-look-ahead)
Toutes les 188 entrees ont leurs features (le fichier couvre toute
la periode du statement). Medians: achat z20 -1,87, distance EMA20
-2,38 USD, return_3m +0,73; vente symetrique (+1,77, +2,42, -0,93).
Le retournement 3m est deja engage dans le sens du trade pour
81,9% des vraies entrees (73,2% sur l'echantillon Dukascopy de
MA-044): le pattern central de MA-044 est CONFIRME sur donnees
HFM completes. Mais la distribution est large: 66 des 70 entrees
manquees par le trigger n'ont pas la sur-extension requise a la
bougie precedente (audit des manquees) — le trigger ne capte que
la sous-population fortement extensionnee des entrees.