# REVUE CRITIQUE DE L'ARCHITECTURE VEX-002 (9 couches → 14 modules)
L'architecture VEX-002 tient sur l'essentiel (veto qualité,
désaisonnalisation avant détection, UNKNOWN). Trois corrections
issues de VEX-003 :
1. SÉPARER Jump Classification et Persistence Assessment de
   l'Expansion Qualification : ce sont deux questions différentes
   (d'où vient le mouvement / va-t-il durer) avec des échecs
   différents (F03 vs F02) — VEX-002 les fusionnait.
2. AJOUTER Execution Conditions comme module à part entière AVANT
   la sortie (le veto coûts ne doit pas être une sous-fonction de
   la qualification) et Uncertainty Management comme module
   transversal explicite (vol-of-vol, désaccord inter-mesures,
   qualité) plutôt qu'un état fourre-tout.
3. Directional Analysis : confirmé OPTIONNEL et supprimable
   (D3/D10) ; le placer après la qualification, jamais en amont
   (sinon la direction contamine la détection).
Sont conservés sans changement : Data Input, Data Quality (veto),
Volatility Measurement, Seasonal Adjustment, Regime Detection,
State Machine, Signal Output (événement journalisé, pas ordre),
Diagnostics & Logging (le journal EST le livrable).
Aucun module supprimé : les 14 modules de la mission correspondent
à des problèmes distincts documentés ; la fusion 002→003 est une
séparation de responsabilités, pas une inflation.
