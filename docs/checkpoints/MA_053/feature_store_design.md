# Composant C — Feature Store point-in-time
feature_registry.csv (10 features v1: momentum 5/30/180 s,
bounce/drop depuis extremes 5 min, ranges 5/15 min, spread,
seconde et heure serveur) genere par
ci_tools/ma053_feature_registry.exporter_registre; calcul par
calculer_features sur fenetres strictement passees. Test
obligatoire vert: corrompre tout le futur apres l'evenement
(mid = 9999) ne change aucune feature. Le registre etend les 18
features designees en MA-052; les features M1 (EMA/zscore) seront
ajoutees en MA-054 avec la meme regle (bougies cloturees).