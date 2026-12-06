# ROBUSTESSE (tests exécutés, suite portée à 25 tests, 25/25)
- Données interrompues puis reprise : trou de 500 min → UNKNOWN
  pendant l'interruption, reprise sans événement rétroactif (test).
- Série trop courte : aucun événement, UNKNOWN permanent (test).
- Volatilité très faible / prix figés : RV nulle mesurée, aucun
  événement artificiel (test) ; sur données réelles, les fenêtres
  figées alimentent l'incertitude (comportement voulu).
- Saut important : classification JUMP_DOMINANT exercée (tests
  formule + moteur sans crash, classe journalisée).
- Expansion prolongée : EXPANSION puis EXPANSION_MATURE atteints
  sur synthétique et sur réel (3 5 62 barres en EXPANSION_MATURE
  sur le corpus) ; DECAY puis retour NORMAL observés et tracés.
- Conditions insuffisantes : score indisponible → pas de détection,
  UNKNOWN journalisé avec cause (score_available dans le journal).
- Anti-fuite (troncature) et déterminisme (double run) : conservés
  et toujours verts après les corrections VEX-007.
Aucun seuil n'a été modifié pour « améliorer » ces résultats ;
les seules modifications sont les corrections de contrat
(VEX007_CORRECTIONS), chacune avec test de non-régression.
