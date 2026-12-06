# MACHINE À ÉTATS VEX-003 (révision de VEX-002)
États retenus (7, aucun ajouté : la complexité doit payer) :
NORMAL, CONTRACTION, TRANSITION, EXPANSION, EXPANSION_MATURE,
DECAY, UNKNOWN. Nouveauté de conception : chaque état porte un
SCORE D'INCERTITUDE (module 14) ; un état « EXPANSION » à
incertitude haute est journalisé comme tel, pas promu en certitude.
Transitions (qualitatives ; seuils = préenregistrement d'étude) :
- NORMAL→CONTRACTION : score désaisonnalisé durablement bas, qualité OK.
- CONTRACTION→TRANSITION : statistic de détection en alerte (rapide) SANS veto qualité/exécution.
- TRANSITION→EXPANSION : confirmation lente + classification non-saut-dominant + persistance.
- TRANSITION→NORMAL : alerte non confirmée (faux départ compté, pas effacé).
- EXPANSION→EXPANSION_MATURE : déplacement déjà réalisé proche des expansions complètes historiques ou efficacité en reflux.
- EXPANSION/MATURE→DECAY : reflux confirmé de la mesure désaisonnalisée.
- DECAY→NORMAL ou DECAY→CONTRACTION selon niveau atteint.
- TOUT→UNKNOWN : trou, spread aberrant, désaccord durable entre mesures, vol-of-vol excessive. UNKNOWN impose l'abstention et se journalise avec sa cause.
- Réinitialisation : après UNKNOWN prolongé, retour seulement via NORMAL (jamais directement en EXPANSION).
Hystérésis entrée/sortie distinctes + durée minimale par état
(anti-oscillation, F10) ; valeurs numériques différées (D9).
Multi-échelle : la machine existe par échelle (ex. intraday) ; un
contexte d'échelle supérieure (régime du jour) est une ENTRÉE de
qualification, pas une seconde machine concurrente — un seul
arbitre : l'état publié est celui de l'échelle de décision.
Cas ambigus : deux lectures contradictoires persistantes →
UNKNOWN plutôt que vote majoritaire silencieux.
