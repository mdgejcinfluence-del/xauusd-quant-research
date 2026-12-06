# ÉTUDE D'ÉVÉNEMENTS — le design à préenregistrer AVANT tout robot
But : mesurer le phénomène, pas chercher un profit.
1. Définition d'événement figée (exemple de structure, seuils à
   inscrire dans VEX_PREREGISTRATION_PROTOCOL avant calcul) :
   compression (percentile bas de RV désaisonnalisée pendant au
   moins X intervalles) suivie d'une transition (statistique de
   détection franchissant son seuil), horodatée à la PREMIÈRE barre
   où l'information est disponible (aucun futur).
2. Non-chevauchement : après un événement, fenêtre morte tant que
   l'état n'est pas revenu à NORMAL (sinon les événements se
   contaminent).
3. Pour chaque événement, mesurer aux horizons 15m/30m/1h/2h/4h :
   RV avant/pendant/après, durée, excursion favorable maximale
   (MFE), défavorable maximale (MAE), efficacité directionnelle,
   probabilité de continuation (barrière +X touchée avant -Y,
   barrières symétriques définies à l'avance), probabilité de
   retournement, temps avant épuisement, spread à la détection et
   pendant la suite, coût estimé conditionnel, mouvement NET après
   coûts réalistes.
4. Question scientifique centrale : l'événement contient-il plus
   d'information qu'une simple prévision de volatilité (comparer à
   des jours tirés au hasard avec même RV prévue) ?
5. Séparation : apprentissage (choix des définitions) / validation /
   test lu une fois ; compteur de configurations consommé avant
   calcul, comme toutes les campagnes du projet.
Livrable attendu de l'étude : des distributions, pas un EA — et un
verdict binaire « le phénomène, net de coûts, mérite ou non une
étape stratégie ».
