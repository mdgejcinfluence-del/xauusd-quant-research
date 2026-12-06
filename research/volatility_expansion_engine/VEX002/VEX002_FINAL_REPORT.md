# RAPPORT FINAL VEX-002 (conception, toujours aucun code ni test)
## Réponses imposées
1. Publications examinées : corpus canonique du domaine (12+
   références commentées en LITERATURE_REVIEW) + inventaires
   GitHub des rounds précédents.
2. Méthodes étudiées : **15** (catalogue + METHOD_COMPARISON.csv).
3. Les plus pertinentes : volatilité réalisée + variation
   bipuissante (mesurer sans confondre sauts et diffusion),
   normalisation saisonnière (retirer le confondant n°1),
   percentiles conditionnels (scores robustes), CUSUM (transition
   à arbitrage explicite).
4. Limites majeures : estimateurs de range (fragiles aux sauts),
   ATR (trop grossier pour fonder un détecteur), détecteurs hors
   ligne (futur interdit en live), GARCH en continu sur MT5
   (recalibrage), tout ce qui dépend du volume réel (absent).
5. Manques du corpus : sens agresseur, carnet, volume réel,
   calendrier d'annonces, spécifications FTMO relevées ; corpus
   ticks historique rapporté mais non ré-inventorié depuis cet
   environnement (barres bid/ask 2021-2026 vérifiées dans le dépôt).
6. Architecture recommandée : 9 couches à droit de veto
   (VEX_ARCHITECTURE_PROPOSAL), machine à états avec UNKNOWN.
7. Décisions déjà prises : D1-D6 (DESIGN_DECISIONS).
8. Décisions différées : D7-D11, toutes renvoyées à l'étude.
9. Maturité documentaire : ÉLEVÉE sur les fondements et l'architecture ;
   NULLE sur la preuve empirique (aucune mesure du phénomène sur
   nos données dans cette mission, volontairement).
10. Prochaine étape logique : préenregistrer et exécuter l'ÉTUDE
    D'ÉVÉNEMENTS (design VEX-001 prêt) sur les barres bid/ask
    vérifiées du dépôt — ou décider de ne pas la lancer. **La fin
    de VEX-002 n'autorise pas à coder VEX.**
## Avertissement d'antériorité (inchangé)
Si l'étude mesure le même phénomène net que les campagnes MA
déjà rejetées, VEX est classée DUPLICATE et fermée.
