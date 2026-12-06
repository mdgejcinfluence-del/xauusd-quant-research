# IC001_ARCHITECTURE_PROPOSAL — architecture proposée (conception seulement, rien n'est construit)
Si et seulement si IC-002 le justifie :
1. Référentiel Python déterministe d'abord (patron VEX-006/007), parité
   MQL5 ensuite seulement (patron VEX-008→012). Aucun EA à ce stade.
2. Modules : Data Input & Quality (réutiliser les contrats VEX) ;
   Impulse Detection (définition primaire figée) ; Quality Gate
   (efficacité, contexte) ; Maturity Model (âge/extension) ;
   Continuation Confirmation ; Invalidation ; Cost Model intégré dès
   la conception (spreads mesurés, scénarios étiquetés) ; Event Journal
   horodaté versionné (contrat JSON type VEX) ; aucune sortie d'ordre.
3. Vetos de conception META ALPHA inchangés : validateur indépendant,
   Risk Manager indépendant, décision binaire — hors périmètre IC-001,
   rappelés pour ne pas être « oubliés » à la conception.
4. Interdits d'architecture : order flow simulé, seuils appris sur
   l'échantillon d'évaluation, dépendance dure à VEX ou FA.
Séquence proposée : IC-002 étude préenregistrée → (si verdict) IC-003
conception → implémentation Python → parité. Aucune étape n'est acquise.
