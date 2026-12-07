# STR002_018_UNANTICIPATED_RISKS_AND_RESEARCH — angles morts (Phase H)
1. Le corpus n'est pas nécessairement le flux HFM : son exporteur d'origine n'est pas documenté ; projeter les spreads du corpus sur le compte HFM est une hypothèse, pas un fait.
2. L'asymétrie pourrait être un artefact de la convention overnight des futures (règlement quotidien, prix de settlement) autant qu'une dérive tradable du spot — les études mélangent ces prix.
3. La « session asiatique » bouge : la montée des sessions électroniques (SHFE nuit, CME Globex) déplace la clientèle ; les bornes de 2018 peuvent être périmées.
4. La détention de fenêtre sans stop de prix expose aux chocs nocturnes (géopolitique) : la capacité 4 du moteur devra traiter un risque de gap que la littérature de saisonnalité ignore.
5. Le triple swap du mercredi et les fériés créent des fenêtres au coût triple — un biais de jour de semaine financier s'ajoute à l'effet jour de semaine statistique.
6. Les semaines DST asymétriques (mars/octobre) peuvent fabriquer ou effacer une « session » si les bornes sont fixes en UTC.
7. Si l'effet est réel mais de quelques bp, il est du même ordre que l'incertitude du prix de borne (clôture M1 contre premier prix actif après gel) — la convention de borne devient un paramètre critique, à figer et à tester en sensibilité déclarée.
8. Littérature contradictoire intégrée : la thèse CBS conclut à la sous-performance après coûts ; les travaux sur l'érosion des anomalies calendaires suggèrent une décroissance post-publication ; aucun travail ne valide le phénomène sur CFD retail. Ces éléments pèsent contre l'enthousiasme, pas contre la constructibilité de l'étude.
