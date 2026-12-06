# COMPORTEMENT TEMPS RÉEL (simulé côté Python, observé côté MQL5)
- Fuite de futur : test de troncature toujours vert — alimenter
  le moteur avec les données coupées à T reproduit exactement les
  événements ≤ T (le préfixe d'identifiants du run complet est
  identique à celui du run tronqué, vérifié dans ce replay).
- Duplication : dans une même exécution, identifiants uniques
  (1 032/1 032) ; aucun événement émis deux fois.
- Redémarrage : par construction (Python comme MQL5), un redémarrage
  retraité l'historique et reproduit les MÊMES événements
  déterministes — désormais étiquetés [REPLAY] dans l'indicateur
  corrigé, ce qui rend la réémission visible et non trompeuse.
- Interruption/reprise : testée (trou → UNKNOWN → récupération
  via NORMAL uniquement), aucun événement rétroactif émis comme neuf.
- Timestamps : l'événement porte l'horodatage de la barre clôturée
  de détection ; l'heure d'impression du journal MT5 est distincte
  et ne doit pas être confondue (cause de l'« anomalie » initiale).
