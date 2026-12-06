# FA004_EVENT_DEFINITIONS — définitions figées (normatif : préenregistrement)
Niveau de référence (identique à FA-002 pour comparabilité exacte) :
extrêmes bid M5 du jour civil précédent valide (≥200/288 barres),
connus à 00:00 du jour courant. Par jour et par direction :
- TENTATIVE : première barre M5 franchissant strictement le niveau.
- Fenêtre d'observation : 12 barres M5 à partir de la tentative incluse.
- OCCUPATION : closes_beyond = nombre de clôtures au-delà du niveau
  dans la fenêtre jusqu'à résolution.
- Groupe A (contrôle FA-002, périmètre exact) : réintégration (clôture
  repassée du bon côté) dans la fenêtre — l'ensemble des confirmés FA-A
  de FA-002, redétecté par le même code de règles.
- Groupe B (ACCEPTATION TEMPORELLE ÉCHOUÉE, primaire) : réintégration
  dans la fenêtre ET closes_beyond ≤ 2 — le marché a visité sans
  construire (au plus 2 clôtures au-delà, soit ≤10 minutes de clôtures
  acceptées sur 60). Sous-ensemble de A, défini AVANT tout résultat.
- Groupe C (ACCEPTATION TEMPORELLE) : pas de réintégration dans la
  fenêtre ET closes_beyond ≥ 6 (au moins la moitié des clôtures au-delà).
- Groupe U (indécis) : ni A/B ni C (occupation 3–5 sans réintégration) —
  compté, jamais promu.
- Confirmation/disponibilité : clôture de la barre de réintégration
  (A/B) ; pour C, clôture de la 12e barre de fenêtre. Mesure après.
- Réfraction : résolution + 12 barres, par jour/direction/niveau (FA-002).
- Invalidation (mesurée) : clôture au-delà de l'extrême de la tentative
  sous 24 barres post-confirmation.
Axe secondaire (revisite) : pour les événements B (et C en contrôle),
zone = intervalle [niveau, extrême de la tentative]. REVISITE = premier
jour présent suivant (offset 1 à 6 en jours présents) dont une barre
M5 touche la zone (high ≥ bas de zone et low ≤ haut de zone, tolérance
zéro — un contact de l'intervalle, pas une « proximité »). Au-delà de
la zone sans contact préalable = dépassement (compté séparément).
