# FA003_KNOWN_ERRORS_AND_BIASES — erreurs connues et parades d'architecture
| Erreur | Parade imposée à la future architecture |
|---|---|
| Niveaux calculés avec le futur (POC/VA du jour avant complétion — F1 FA-001) | Niveaux strictement ex ante, assertion + troncation dans les tests |
| Confirmation rétroactive / détection sur sa continuation | Chaîne candidat→confirmation→disponibilité séparée, timestamps journalisés |
| Confusion sweep / Failed Auction / retracement | Taxonomie par exigences (événement + acceptation + délai), étiquettes distinctes |
| Excursion prise pour acceptation | Acceptation = temps (TPO) passé au-delà, jamais la seule excursion |
| VWAP mal utilisé / POC-volume sur tick CFD | POC-TPO déclaré uniquement ; tick volume PARTIEL, jamais « volume réel » |
| Absorption « vue » sur bougies | Interdit : prix+temps seulement, publié comme tel |
| Sélection rétrospective des meilleurs niveaux/sessions/horizons | Une définition primaire, grille figée au préenregistrement, sessions en heure enregistrée déclarées |
| Multiplicité (4 définitions × horizons × sessions) | Compteur de tests consommé avant calcul ; une primaire, une secondaire max |
| Chevauchement des événements | Réfraction figée + IC par grappes de jours |
| Spread ignoré / slippage inventé | Bid/ask mesurés des deux côtés ; scénarios étiquetés ; commission inconnue déclarée |
| Survivorship/sélection des jours « propres » | Éligibilité mécanique déclarée (jours valides), trous jamais imputés |
| Détection tardive vendue comme précision | Délai de confirmation publié comme coût, reste mesuré après disponibilité |
