# FA004_ROBUSTNESS_TESTS — robustesse (grille figée)
- Horizons : B négatif aux 5 horizons, OOS comme DEV.
- Années : aucune complète positive (ANNUAL_STABILITY).
- Sessions : aucun créneau positif (SESSION_ANALYSIS).
- Invalidation : B 59,5 % > A-part 35,4 % — la « discrimination »
  temporelle existe mais de signe opposé à l'hypothèse, de façon
  cohérente avec le fade aggravé.
- Contrôles : périmètre FA-002 reproduit exactement ; contrôle C
  interne mesuré à l'identique.
- Dépendance : IC par grappes de jours ; la borne haute de
  l'IC de la différence B−A∪B (+7,05) n'atteint même pas le seuil
  de discrimination figé de +2,0 en estimation centrale (−1,23).
- Exclusions : revisite non observable 44 événements comptés ;
  événements U : 0 (la classification couvre tout le champ).
- Anti-fuite/replay : CAUSALITY_AUDIT (200/200, hash identique).
Non testé (interdit) : autre plafond d'occupation que ≤2, autre
fenêtre que 12, autre niveau que la veille, filtre de session —
les tester maintenant serait exactement la multiplication de
définitions que le critère de fermeture interdit.
