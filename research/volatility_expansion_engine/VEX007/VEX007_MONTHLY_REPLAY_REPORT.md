# REPLAY MENSUEL — JUILLET 2023 (chauffe depuis janvier 2023)
Barres traitées dans le mois : 6336 M5. Détections : 18 ;
événements EXPANSION : 18 ; faux départs (TRANSITION→NORMAL) : 0.
Répartition des états (barres) : [['UNKNOWN', 2841], ['NORMAL', 2556], ['DECAY', 439], ['EXPANSION_MATURE', 285], ['EXPANSION', 197], ['TRANSITION', 18]].
UNKNOWN : 44.8% du mois — concentré sur les fenêtres à barres
figées/absentes de la source (cf. analyse UNKNOWN), y compris en
pleine journée : c'est la qualité du fichier, pas une session.
Épisodes d'expansion : 18 ; durées (barres M5, top) :
[24, 26, 26, 29, 31, 32, 37, 41, 42, 75] — soit jusqu'à ~6 heures pour le plus long,
cohérent avec les durées médianes de l'étude VEX-004 (retour du
score sous 1,0 en 25-67 barres selon la période).
Exemples concrets (journalisés, champs complets au schéma) :
- 2023-07-05T18:30:00 score 2.13, GRADUAL, spread 1.77 bp, U=0.1538, EXEC_OK
- 2023-07-05T22:35:00 score 2.06, GRADUAL, spread 2.25 bp, U=0.3902, EXEC_OK
- 2023-07-06T12:20:00 score 5.15, GRADUAL, spread 1.83 bp, U=0.2334, EXEC_OK
- 2023-07-07T12:30:00 score 2.65, GRADUAL, spread 2.35 bp, U=0.1237, EXEC_OK
- 2023-07-09T22:35:00 score 2.43, GRADUAL, spread 2.02 bp, U=0.3879, EXEC_OK
Délais de détection : par construction du référentiel, l'alarme
est émise à la première barre où le score désaisonnalisé franchit
le seuil (le « délai nul » de l'étude est une tautologie déjà
déclarée) ; la grandeur honnête rapportée ici est le délai de
CONFIRMATION (TRANSITION→EXPANSION, confirm_bars) et les durées.
Aucune transition interdite observée ; aucun événement sans cause
journalisée. Rappel : détecter une expansion n'est pas une
rentabilité — aucun résultat financier n'est présenté.
