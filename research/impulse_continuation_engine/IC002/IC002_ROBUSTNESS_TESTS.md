# IC002_ROBUSTNESS_TESTS — robustesse (grille figée uniquement)
- Horizons : négatif aux 5 horizons figés (5→120 min), en OOS comme en DEV.
- Années : aucune positive sur 6 (ANNUAL_STABILITY).
- Sessions : aucun créneau positif (SESSION_ANALYSIS).
- Maturité descriptive (|score| ≥ 3) : −1,99 bp — renforcer le seuil
  après coup ne sauverait rien et est de toute façon interdit.
- Témoins appariés : −2,59 bp OOS ; l'impulsion qualifiée fait MOINS
  bien que le mouvement ordinaire (Q2 faux) — pas un artefact de témoin
  favorable.
- Dépendance statistique : IC par grappes de jours (2000 tirages,
  graine figée) ; réfraction 12 barres ; les IC grappes restent
  entièrement négatifs sur le critère primaire OOS.
- Données dégradées : 32 événements en spread dégradé, rien conclu.
- Anti-fuite/replay : CAUSALITY_AUDIT (200/200, hash identique).
- Périodes non contiguës : aucun calcul trans-trou ; débuts de
  segment inéligibles plutôt qu'imputés.
Non testé (interdit sans nouveau préenregistrement) : autres fenêtres
W, autres seuils, filtres de session, confirmation par pullback,
gestion de sortie par MFE. Les tester maintenant serait du data snooping.
