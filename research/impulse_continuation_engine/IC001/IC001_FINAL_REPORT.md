# IC001_FINAL_REPORT — Impulse Continuation Engine, recherche (IC-001)
Recherche seulement : aucun moteur développé, aucune étude lancée,
aucun seuil choisi, FA-C/FA-D non rouvertes (mandat).
## Ce que la recherche établit
- Le momentum est réel mais ses preuves vivent ailleurs : mensuel
  diversifié sur futures (or inclus, déjà alloué à PANEL-C1 non lancé)
  et motif calendaire intraday premier→dernier (actions/ETF, éteint
  dans une réplication post-2013). À l'horizon d'IC — minutes à heures,
  événementiel, un instrument, CFD — la littérature honnête prédit
  autant le retournement de liquidité que la continuation.
- La distinction théorique décisive (impact informationnel qui
  persiste vs impact de liquidité qui se résorbe) n'est pas observable
  directement sur notre flux (ni flux signé, ni carnet, ni volume
  réel) : IC devra qualifier les impulsions par le trajet de prix
  (déplacement normalisé, efficacité, tenue) et payer le spread réel.
- Nos données suffisent à trancher empiriquement : 239 328 barres M5
  bid/ask, spreads mesurés, procédure d'étude éprouvée (FA-002 :
  préenregistrement hashé, troncation 200/200, témoins appariés).
- Deux garde-fous d'honnêteté : (i) l'hypothèse de continuation est en
  partie GÉNÉRÉE par le témoin de FA-002 sur ces mêmes données — IC-002
  la déclarera et ne la présentera pas comme confirmation indépendante ;
  (ii) si le reste net retombe sur les territoires breakouts déjà
  rejetés par le projet, classement DUPLICATE sans complaisance.
## Définitions candidates livrées
IC-A déplacement normalisé × efficacité (primaire candidate), IC-B
persistance (trop corrélée pour co-primaire), IC-C momentum de séance
(secondaire descriptive). Étapes détection/qualification/maturité/
confirmation/mesure/invalidation séparées ; la fuite détection-sur-
continuation est interdite par construction.
## VERDICT : READY_FOR_TARGETED_EVENT_STUDY
Ni READY_FOR_TECHNICAL_DESIGN (le reste après détection est inconnu —
concevoir maintenant serait bâtir sur l'espoir documenté en
PROFITABILITY_EVIDENCE), ni BLOCKED_BY_DATA_LIMITATIONS (les données
prix/spread répondent à la question prix ; seul l'order flow est hors
de portée, et il est exclu des définitions), ni RESEARCH_INCONCLUSIVE
(la question est tranchable par le protocole FA-002 déjà éprouvé).
Prochaine étape proposée (à ordonner) : IC-002, étude d'événements
préenregistrée — une définition primaire (IC-A recommandée comme
candidate à figer), le témoin « franchissement accepté » de FA-002 en
contrôle déclaré, horizons et coûts figés avant calcul, compteur de
multiplicité consommé, stabilité par année comme critère de verdict.
profitable_edge = False. Démo uniquement. Aucun EA, aucun ordre.
