# MICROSTRUCTURE — mesurable, inférable, inaccessible
Mesurable sur nos données (M1 bid/ask) : spread par instant et par
état, excursions au-delà d'un niveau en prix bid ET ask (un
franchissement « en bid seul » peut être un artefact de spread :
le niveau doit être testé sur le prix exécutable pertinent),
vitesse de traversée, temps passé par niveau (TPO), réintégration.
Inférable seulement : l'absorption (un niveau tient malgré les
transactions agressives) — sans flux d'ordres signés, on ne voit
que le résultat (le prix ne traverse pas), jamais la cause.
Inaccessible sur CFD : agresseur, delta/CVD réels, carnet,
profondeur, volume réel échangé. Le tick volume compte des
cotations (ETUDE-VOLUME-001 : correspondance PARTIELLE avec
l'activité des futures ; niveaux fins POC/LVN non reconstructibles).
Conséquence directe : tout concept AMT défini en VOLUME (POC
volume, HVN/LVN) est déclassé en version TEMPS (TPO) chez nous,
et cette substitution doit être déclarée partout où elle est faite.
Les clusters de stops (Osler) justifient le choix de niveaux
« obvious » (plus haut/bas de la veille, extrêmes de session,
nombres ronds) plutôt que des niveaux exotiques calculés.
