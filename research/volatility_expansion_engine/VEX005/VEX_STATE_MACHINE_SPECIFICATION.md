# MACHINE À ÉTATS — SPÉCIFICATION
États : NORMAL, CONTRACTION, TRANSITION, EXPANSION,
EXPANSION_MATURE, DECAY, UNKNOWN. Chaque état publié porte (état,
âge en barres, score d'incertitude U).
## Conditions (qualitatives ; les bornes sont des paramètres de configuration, VEX_CONFIGURATION_SPECIFICATION)
- → UNKNOWN : drapeau qualité bloquant, S indisponible au-delà de
  cfg.unknown_max_bars, U > cfg.uncertainty_max, contradiction
  durable entre RV et l'estimateur de contrôle. UNKNOWN est un
  état NORMAL de protection : il se journalise avec sa cause.
- UNKNOWN → NORMAL : conditions saines rétablies pendant
  cfg.recovery_bars consécutives. Aucune autre sortie d'UNKNOWN.
- NORMAL → CONTRACTION : Q_t ≤ cfg.q_compression de façon durable
  (≥ cfg.min_state_bars). CONTRACTION → NORMAL : Q repasse au-dessus.
- CONTRACTION|NORMAL → TRANSITION : alarme seuil (spec §5) hors
  réfraction, J non dominant OU dominant journalisé comme tel.
- TRANSITION → EXPANSION : persistance confirmée (S reste
  ≥ cfg.score_hold pendant cfg.confirm_bars) et qualification OK.
- TRANSITION → NORMAL : non-confirmation dans cfg.confirm_bars
  (faux départ compté au journal, jamais effacé).
- EXPANSION → EXPANSION_MATURE : critère de maturité (spec §6).
- EXPANSION|EXPANSION_MATURE → DECAY : S retombe sous
  cfg.score_decay (< score_hold : hystérésis obligatoire).
- DECAY → NORMAL : S revenu dans la distribution ordinaire
  (Q sous cfg.q_normal) ; DECAY → CONTRACTION si Q ≤ q_compression.
- TRANSITION → EXPANSION directe interdite sans passer les
  confirm_bars ; EXPANSION → CONTRACTION directe interdite
  (passer par DECAY) ; tout → EXPANSION sans TRANSITION interdit
  sauf reprise après UNKNOWN via NORMAL→TRANSITION.
## Réinitialisation
Après un GAP majeur ou un redémarrage : état UNKNOWN, fenêtres
rechargées depuis l'historique disponible, aucun événement émis
avant cfg.warmup_bars barres valides.
## Événements répétés
Réfraction cfg.refractory_bars après chaque alarme ; un seul
événement par traversée d'état ; les ré-alarmes dans le même
épisode sont des MISES À JOUR du même event_id, pas de nouveaux signaux.
## Contradictions entre modules
Qualification REJECTED pendant TRANSITION → retour NORMAL journalisé ;
Execution BLOCKED ne modifie pas l'état (l'état décrit le marché,
l'exécution décrit l'exploitabilité — jamais confondus) ;
Incertitude haute → UNKNOWN quel que soit le score.
