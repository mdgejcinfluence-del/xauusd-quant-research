# FA003_AUCTION_MARKET_THEORY — théorie des enchères de marché (AMT)
Cadre (Steidlmayer ; Dalton, Jones & Dalton, « Mind Over Markets »,
ouvrage de référence praticien, niveau B) : le marché est une enchère
continue qui cherche les prix où l'échange se facilite. Concepts :
- DÉCOUVERTE DE PRIX : le marché sonde au-delà de la valeur perçue
  pour trouver (ou non) de nouveaux participants.
- ACCEPTATION : un prix est accepté quand l'échange s'y DÉROULE DANS
  LE TEMPS (activité répétée, construction de valeur : le temps passé
  et le volume échangé à ce niveau augmentent). Un prix traversé une
  fois n'est pas accepté : il est seulement VISITÉ.
- REJET : retour rapide sans construction (queues/excess en TPO,
  single prints) — le marché a testé et refusé.
- ÉQUILIBRE/DESEQUILIBRE (balance/imbalance) : zones où l'enchère
  tourne (balance) contre phases directionnelles où la valeur migre.
- MIGRATION DE VALEUR : le déplacement durable de la zone de valeur
  (VA/POC) est la signature d'une acceptation à l'échelle de la session.
- ENCHÈRE INACHEVÉE (poor high/low) : extrême atteint sans rejet net
  (plusieurs TPO empilés) → attente documentée de revisite ultérieure.
- ENCHÈRE ÉCHOUÉE (failed auction) : sonde au-delà d'une référence
  connue qui n'attire pas l'activité nécessaire pour continuer
  (formulation recoupée des résumés de Mind Over Markets) ; chez
  Barros, échec à RESTER hors de l'Initial Balance (voir MARKET_PROFILE).
Distinction fondatrice pour toute la suite : traverser ≠ accepter.
L'acceptation est une propriété TEMPS (et idéalement volume) passé
au-delà du niveau, pas une propriété du franchissement lui-même.
C'est exactement la dimension que la définition FA-002 primaire ne
mesurait pas (voir CRITICAL_REVIEW, question 5).
