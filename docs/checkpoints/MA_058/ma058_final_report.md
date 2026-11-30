# MA-058 — Conclusion Cas A borne: donnees les entrees du trader, notre gestion sait les exploiter — la detection reste le maillon manquant
Le replay etait aveugle (aucun acces aux sorties du trader,
teste par programme), aligne (372/374 entrees retrouvees a
0,03 USD median dans le flux HFM), et compare en unite commune
honnête (USD de prix par 0,01 lot, car les volumes sont ceux
du compte copieur). Resultat: le moteur d'inventaire fige
capte +1,522 USD par unite contre +1,754 pour le trader (86%),
avec un win rate superieur (99,5% contre 96,3%) et une duree
mediane identique; le moteur sans gestion ne capte que +0,116.
La decomposition est donc claire et elle renverse la lecture
de MA-054: la gestion par ajouts ne vaut rien sur des entrees
quelconques, mais elle valorise presque integralement des
entrees de qualite. Ce qui nous separe encore du trader tient
en deux comportements extremes: il laisse courir certains
gagnants plus loin (50 paniers ou nous encaissons trop tot) et
il traverse sans stop le drawdown qui produit notre unique
catastrophe (-35,13 contre son +0,34 sur T1-B-001).
Si un bon trader nous donne ses entrees, notre moteur sait
gerer la suite — presque. La suite logique n'est donc ni un
nouveau moteur ni une septieme transformation: c'est la
detection, dont MA-048 a montre qu'elle n'est pas identifiable
sur ces deux mois, ou l'acces a des donnees nouvelles.
Aucune rentabilite prospective annoncee; aucun trading reel.