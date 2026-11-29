# Validation independante
(1) Calculateur financier n2 (ma039_validator.py, zero fonction
partagee): -50,55253 USD, identique. (2) Identite de contrat
reverifiee sur le releve certifie independant (374/374). (3) Le
rejeu MA-039 reproduit le controle REF-C mars-septembre exact
(4 045 paniers, +14 057,5bp, controle true dans
BASKETS_CONTROL_MA039.json) avec un moteur derive mais desactive
dans ses options pour REF-C. (4) Echec CI transitoire du premier
run phase 2 (46319831675, 47s, aucun artefact) documente; le rerun
46320012300 a reussi avec le meme code moteur (seul l ajout d un
journal d erreur les distingue): cause classee transitoire
(telechargement), non reproduite.