# FA002_EVENT_DEFINITIONS — définitions causales figées
Voir `FA002_PREREGISTRATION.md` (document normatif) et
`config/fa002_config.json` (paramètres machine). Résumé :
## FA-A (PRIMAIRE) — sweep du plus haut/bas de la veille, réintégration
- Barres M5 construites depuis M1 bid (OHLC) et M1 ask (OHLC) ;
  segments continus = trous ≤ 10 min.
- Niveau L : plus haut (resp. plus bas) bid M5 du **jour civil précédent
  valide** (≥ 200 barres M5 présentes sur 288, segment continu couvrant
  le jour). Connu à 00:00 du jour courant : ex ante, aucune fuite.
- Candidat (sweep) : première barre M5 du jour dont high > L_high
  (resp. low < L_low), strictement. Timestamp candidat = clôture de
  cette barre. Excursion = dépassement maximal au-delà de L.
- Réintégration : une barre clôture ≤ L_high (resp. ≥ L_low) dans les
  **12 barres M5 (60 min)** suivant la première barre de sweep incluse.
- Confirmation : **clôture de la barre de réintégration**. C'est la
  première disponibilité du signal ; tout mouvement est mesuré APRÈS.
- Faux départ : sweep sans réintégration sous 12 barres (compté, jamais
  promu après coup).
- Invalidation post-confirmation : clôture au-delà de l'extrême du sweep
  dans les 24 barres suivant la confirmation = rejet échoué (mesuré).
- Réfraction : après le début d'un candidat, aucun nouveau candidat
  même jour/même direction/même niveau avant résolution (confirmation
  ou expiration) + 12 barres.
## FA-B (SECONDAIRE, descriptive) — Barros / Initial Balance
- IB = barres 07:00–07:59 heure enregistrée du jour même, exige ≥ 10/12
  barres M5 ; niveaux = high/low bid de l'IB, connus à 08:00.
- Sweep + réintégration : mêmes règles que FA-A, candidats seulement
  de 08:00 à 21:00 heure enregistrée. Justification préenregistrée :
  reconstruction fiable (prix/temps seuls), fidélité à Barros (FA-001).
- FA-C (acceptation échouée) et FA-D (contexte de valeur) : **candidates
  documentées FA-001, NON testées en FA-002** (discipline anti-multiplicité).
## Ce qui n'est jamais utilisé
Aucune clôture future, aucune excursion future, aucun niveau calculé
avec des données postérieures à son instant d'usage, aucune
confirmation rétroactive. Tests anti-fuite par troncation et replay
imposés par le préenregistrement.
