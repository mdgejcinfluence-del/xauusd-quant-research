# Integrite des donnees
Onze fichiers Dukascopy (oct. 5-8, nov. 20 et 22-27) charges avec
schema ts/bid/ask, tri chronologique, empreintes SHA-256 consignees
dans DATA_CONTROL.csv. Couverture partielle assumee: plusieurs
journees tronquees (debut/fin de journee manquants), trous
inter-jours traites par la censure moteur (>10min: panier ouvert
classe latent). Aucune journee fabriquee ni completee.