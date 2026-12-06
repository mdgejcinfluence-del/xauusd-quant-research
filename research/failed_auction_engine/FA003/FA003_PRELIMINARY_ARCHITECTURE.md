# FA003_PRELIMINARY_ARCHITECTURE — architecture conceptuelle PRÉPARATOIRE (aucun code, aucun seuil)
Proposition conditionnelle (ne devient conception que si une future
étude préenregistrée la justifie) :
1. Market Context — entrées : barres M5 bid/ask, étiquettes VEX en
   lecture seule ; sorties : contexte (session en heure enregistrée,
   régime) ; incertitude : fuseau non confirmé.
2. Reference Level Identification — niveaux EX ANTE uniquement
   (extrêmes de veille, IB conventionnelle, VAH/VAL TPO de veille) ;
   sortie : niveaux datés et versionnés ; incertitude : jours valides.
3. Auction Attempt Detection — franchissement d'un niveau par prix
   exécutable ; sortie : candidat horodaté ; jamais une confirmation.
4. Acceptance Monitoring — LE composant différenciant : temps passé
   au-delà du niveau, construction TPO hors niveau, migration du
   POC-TPO ; sortie : ACCEPTED / NOT_ACCEPTED / UNDECIDED à fenêtre
   figée (à préenregistrer) ; incertitude : proxy temporel du flux.
5. Rejection Detection — perte du niveau après non-acceptation ;
   sortie : événement d'échec d'enchère candidat confirmé.
6. Confirmation — conditions figées additionnelles si l'étude les
   justifie ; timestamp de disponibilité = dernière condition.
7. Invalidation — acceptation tardive ou clôture au-delà de
   l'extrême ; journalisée, symétrique.
8. Event Classification — étiquettes (session, contexte VEX, type de
   niveau, horizon de revisite) — descriptives, jamais des filtres
   découverts après coup.
9. Event Lifecycle — états candidat→surveillé→confirmé/invalidé/expiré,
   réfraction, journal complet (patron VEX : JSON horodaté versionné).
10. Output Interface / Logging — événements et refus journalisés ;
    AUCUNE sortie d'ordre (le moteur mesurerait et classerait ;
    l'exploitation resterait à prouver séparément).
Chaque composant devra, en conception réelle, publier ses règles
figées et ses tests anti-fuite (troncation/replay, patron FA-002).
