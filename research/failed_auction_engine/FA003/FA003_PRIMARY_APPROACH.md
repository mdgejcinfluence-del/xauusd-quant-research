# FA003_PRIMARY_APPROACH — approche principale recommandée
## Failed Auction par ACCEPTATION ÉCHOUÉE (M3), avec la revisite multi-jours (M2b) comme prédiction secondaire préenregistrée
Définition conceptuelle (aucun seuil figé ici) : tentative au-delà
d'un niveau de référence ex ante ; surveillance de l'acceptation par
le TEMPS passé au-delà et la construction TPO ; échec déclaré quand
le prix perd le niveau sans avoir construit — la réintégration seule
ne suffit plus, c'est l'absence d'acceptation qui confirme.
Pourquoi elle, argumentaire :
- Elle attaque le point faible MESURÉ de FA-002 (confirmation par
  réintégration non discriminante, invalidation 50,8 %) par une
  exigence que FA-A ne contenait pas — ce n'est pas un renommage :
  l'information ajoutée (le temps de construction) est nommée,
  observable et causale.
- Elle est fidèle au mécanisme AMT (traverser ≠ accepter) et au
  cadre microstructural (impact temporaire qui se résorbe faute
  d'acceptation), sans prétendre observer le flux.
- Elle est faisable sur nos données (prix+TPO ex ante) et portable
  (Python puis MQL5, patron VEX) SI elle survit d'abord à une étude.
- La branche M2b (revisite de zone sous ~5–6 jours, allégation
  praticienne chiffrée donc falsifiable) donne à la même étude une
  seconde prédiction datée, d'horizon jours — là où FA-002 n'a rien
  mesuré au-delà de 120 minutes.
Conditions NON négociables avant toute conception technique :
(1) nouveau préenregistrement (une primaire M3, M2b en secondaire
déclarée, compteur de multiplicité consommé) ; (2) critères de
discrimination contre les témoins « acceptés » de FA-002 figés à
l'avance — si M3 ne discrimine pas mieux que la réintégration, la
famille entière se ferme ; (3) stabilité par année comme critère de
verdict ; (4) justification ex ante de chaque fenêtre (acceptation,
revisite), jamais ajustée après lecture.
Statut : approche de recherche justifiée, PAS un design validé,
PAS une rentabilité.
