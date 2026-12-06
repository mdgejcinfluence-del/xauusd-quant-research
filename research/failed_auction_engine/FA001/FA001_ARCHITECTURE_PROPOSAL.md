# ARCHITECTURE PROPOSÉE (15 responsabilités, à justifier en conception)
1 Data Input (barres bid/ask clôturées) — 2 Data Quality (veto,
UNKNOWN) — 3 Reference Level Detection (niveaux EX ANTE datés :
veille, session, IB, VA-TPO, ronds ; chaque niveau porte sa source
et son instant de validité — c'est le module anti-fuite F1) —
4 Auction Context (TPO, POC-TPO, valeur de la veille, balance) —
5 Breakout Detection (franchissement sur prix exécutable, anti-F2) —
6 Acceptance Assessment (temps construit hors niveau) —
7 Failure Detection (réintégration dans le délai préenregistré) —
8 Rejection Measurement (excursion, vitesse, part de sauts) —
9 Confirmation (clôture/structure, délai journalisé) —
10 Persistence (l'épisode vit-il encore, invalidation surveillée) —
11 State Machine (IDLE→LEVEL_ARMED→PROBE→ACCEPTANCE_TEST→
FAILED/CONFIRMED→COMPLETED/INVALIDATED→UNKNOWN ; noms à figer en
conception) — 12 Uncertainty (qualité, niveau ambigu, spread) —
13 Execution Conditions (spread conditionnel, créneaux, veto) —
14 Event Output (schéma type VEX, déterministe) — 15 Diagnostics
& Logging (épisodes refusés et invalidés journalisés, pas seulement
les confirmés). Direction : pas de module directionnel en propre —
le sens de l'événement (rejet haussier/baissier) est une propriété
de l'événement, pas une prédiction ; toute couche d'exploitation
est hors du moteur, comme pour VEX.
