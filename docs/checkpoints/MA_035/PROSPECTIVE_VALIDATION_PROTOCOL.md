# Protocole de validation prospective (dispositif pret, en attente)
Script gele: ci_tools/ma035_prospective.py. Parametres figes seq606:
REF-C (plafond 5, stop -60bp) et V12 (plafond 8, stop -40bp), entree
et gestion identiques par ailleurs. Le dispositif: verifie les
SHA-256 des partitions contre le manifeste MA-021, REFUSE toute
partition anterieure au 2026-10-01, reconstruit les barres M1,
execute les deux moteurs sur les memes donnees, archive paniers et
metriques sans aucun ajustement de parametres. Etat: aucune
partition certifiee posterieure a septembre 2026 n est disponible
(octobre-novembre ne sont couverts que par des fenetres Dukascopy
partielles deja utilisees): le dispositif est en ATTENTE, aucune
validation prospective n est fabriquee.