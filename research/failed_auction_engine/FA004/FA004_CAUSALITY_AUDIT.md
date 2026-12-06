# FA004_CAUSALITY_AUDIT
- Niveaux strictement de la veille (assertion par jour, PASS) ; fenêtre
  de 12 barres close avant toute mesure ; disponibilité = clôture de
  réintégration (A/B) ou de la 12e barre (C) ; mesure dès l'ouverture suivante.
- Troncation : **200/200** événements (groupe inclus) reproduits à
  l'identique sur la journée tronquée à la confirmation.
- Replay intégral : hash du fichier d'événements identique entre deux
  exécutions (`1ca4028f…`).
- Validation croisée du contrôle : le groupe A∪B redétecté reproduit
  EXACTEMENT les chiffres publiés de FA-002 (DEV −2,44 bp n=979 ;
  VAL +0,50 n=144 ; OOS −3,88 n=349) — le périmètre de contrôle est
  donc celui de FA-002 au sens strict, sans redéfinition silencieuse.
- Chevauchement : réfraction 12 barres après résolution (héritée) ;
  dépendance traitée par bootstrap par grappes de jours partout où
  une incertitude est publiée.
