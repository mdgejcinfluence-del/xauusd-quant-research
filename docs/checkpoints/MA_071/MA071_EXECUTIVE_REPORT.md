# MA-071 — Verdict Cas C: la piste bid/ask est fermee, y compris au niveau tick brut
La derniere information encore inexploitee de nos donnees —
les 60 secondes de ticks precedant chaque entree — a ete
testee selon le protocole preenregistre (16 features figees,
1 402 temoins tires sans fuite, seuil dev jamais re-ajuste).
Resultat, sans ambiguite: invisibles contre temoins AUC test
0,549 (critere 0,70); BUY 0,464; SELL 0,556; precision au taux
de base reel 6,4% pour 235 alertes — a peine au-dessus du
taux de base de 5,7%, avec 93,6% de fausses alertes. Aucune
variable isolee ne depasse 0,59: les intervalles entre
cotations confirment seulement le 'calme' deja decrit en
MA-070. Ce n'etait donc pas un probleme de granularite: des
features M1 (MA-059) aux ticks bruts, la minute qui precede
ces entrees ne contient pas d'evenement distinctif mesurable.
Conformement a la regle de decision ecrite avant l'ouverture
des donnees, la voie bid/ask est fermee definitivement: pas
de transformation supplementaire, pas de modele de plus.
Ce qui reste ouvert ne depend plus de nos archives: les
protocoles prospectifs scelles (donnees futures reelles) ou
une information d'une autre nature (profondeur, flux) si elle
devient un jour accessible sans depense. Le programme sait
desormais, de facon demontree plutot que supposee, que le
declencheur de 45% des entrees de TRADER_003 n'est pas dans
les prix que nous possedons.