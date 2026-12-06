# MICROSTRUCTURE ET QUALITÉ DES DONNÉES
Relations établies : le spread s'élargit quand la volatilité monte
(les teneurs de marché se protègent) — donc le coût d'entrée est
maximal exactement quand un détecteur d'expansion veut entrer ; le
slippage croît avec la vitesse du marché ; bid-ask bounce gonfle
artificiellement la variance mesurée à très haute fréquence (d'où
le choix de fréquence par « signature plot » : la variance réalisée
en fonction de la fréquence doit se stabiliser).
Disponible dans NOTRE corpus accessible (vérifié ce jour) : barres
1 minute BID et ASK séparées XAUUSD (et EURUSD) 2021-2026 dans le
dépôt (docs/checkpoints/PROGRAMME_EDGE/bars/, ex. colonnes
bid_o/h/l/c et ask_o/h/l/c) → spread minute par minute calculable,
c'est un actif réel du projet. Le corpus de ticks historique
(685 M) est recensé dans les certifications du projet mais n'est
pas ré-inventoriable depuis cet environnement (packs externes/
scellés, non ouverts) : toute affirmation dessus reste « rapporté,
non revérifié ici ».
Non disponible : sens agresseur des transactions, carnet, volume
réel échangé (le tick volume CFD compte des cotations, pas des
échanges — ETUDE-VOLUME-001 : correspondance PARTIELLE seulement),
profondeur, annulations. Tout mécanisme qui en dépend est classé
NEEDS_DATA, pas approximé en silence.
