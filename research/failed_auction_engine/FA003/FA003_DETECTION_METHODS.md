# FA003_DETECTION_METHODS — méthodes de détection comparées
Pour chaque méthode : mécanisme / données / confirmation / invalidation /
risques (faux positifs, retard, fuite) / faisabilité CFD / implémentabilité.
M1. Cassure + réintégration (sweep simple) — mécanisme : piégeage de
  stops ; données : prix ; confirmation : clôture réintégrée sous délai
  figé ; invalidation : clôture au-delà de l'extrême. Risques : très
  fréquent en basse UT, confirmation faible. **C'est FA-A de FA-002 :
  MESURÉE, fade non exploitable (net120 OOS −3,88 bp). Ne pas retester.**
M2. Barros/IB — même famille, niveau = IB, exigence de retour dans
  l'IB ; FA-B de FA-002 (secondaire descriptive, même conclusion).
  La variante praticienne complète (revisite sous 5–6 j) n'a jamais
  été notre mesure : horizon différent (voir PRIMARY_APPROACH).
M3. Acceptation échouée (temps au-delà du niveau) — mécanisme : le
  marché visite puis REFUSE de construire (temps hors niveau court,
  aucune migration de valeur) puis perd le niveau ; données : prix +
  temps par niveau (TPO) ; confirmation : perte du niveau après
  fenêtre d'acceptation échouée ; invalidation : construction tardive
  (le prix finit par accepter). Risques : définition de la fenêtre et
  du « construire » à figer ; détection plus tardive que M1 (prix de
  l'information supplémentaire). **C'est FA-C de FA-001 : documentée,
  JAMAIS testée. Distincte de M1 par l'exigence d'acceptation temporelle.**
M4. Contexte de valeur (VAH/VAL veille, POC-TPO non migrant) — FA-D
  de FA-001 : documentée, jamais testée ; exige profils TPO ex ante
  rigoureux (anti-F1) ; plus lourde, proche de M3.
M5. Structure de bougies (mèches, engulfing…) — populaire, définitions
  floues, non causale proprement (la « confirmation » est souvent la
  bougie suivante choisie après coup) : ABANDONNÉE comme primaire.
M6. Order flow (absorption mesurée) — la plus probante en théorie,
  INFAISABLE sur nos données : abandonnée faute d'observable, pas
  faute d'intérêt (réouverture conditionnée à des données futures réelles).
M7. Poor high/low et excess (enchères inachevées) — horizon jours,
  revisite attendue ; testable en prix+TPO ; famille voisine de M3
  mais événement différent (pas de franchissement-rejet ponctuel) :
  candidate secondaire documentée, pas primaire.
