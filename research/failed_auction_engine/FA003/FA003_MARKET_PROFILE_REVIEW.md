# FA003_MARKET_PROFILE_REVIEW — Market Profile / TPO : descriptif vs testable
Concepts (Dalton ; sources spécialisées recoupées) :
- INITIAL BALANCE (IB) : range de la première heure de session —
  l'enchère d'ouverture établit une première balance.
- VALUE AREA (VA, ~70 % du volume/TPO), VAH/VAL, POC : zone et prix
  d'acceptation maximale de la session.
- SINGLE PRINTS : prix traversés sans retour dans la période —
  rejet rapide, zones de réparation potentielles.
- EXCESS (queues) : rejet net en extrême (1–2 TPO) = fin d'enchère ;
  le Failed Auction de Barros en est la version « faible » : échec à
  tenir hors IB plus de ~30 minutes, retour dans l'IB, puis mouvement
  vers l'autre bord (formulation praticienne recoupée, niveau C).
- POOR HIGH/LOW : extrême sans excess → enchère inachevée, revisite
  attendue (horizon jours).
- RESPONSIVE vs INITIATIVE activity : réaction à un prix perçu cher/
  bon marché (ramène vers la valeur) vs volonté de payer au-delà
  (déplace la valeur).
Testabilité quantitative (notre grille) : IB, VA, POC-TPO, temps par
niveau sont calculables sur prix+temps (TPO) sans volume réel — à
condition d'être calculés EX ANTE (le défaut F1 de FA-001 : utiliser
le POC/VA du jour avant sa complétion). « Initiative/responsive »
exige le flux agresseur : NON observable sur CFD (voir ORDER_FLOW).
Le POC-volume est interdit chez nous (tick volume PARTIEL) ; seul le
POC-TPO déclaré est admissible (conclusion FA-001 inchangée).
Limite de session : l'IB suppose une session à ouverture réelle ;
XAUUSD CFD est quasi continu et notre fuseau n'est pas confirmé —
toute IB chez nous est une convention d'heure enregistrée à déclarer.
