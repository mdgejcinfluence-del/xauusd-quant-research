# MACHINE À ÉTATS (conceptuelle, aucun seuil figé ici)
États : NORMAL, CONTRACTION, TRANSITION, EXPANSION,
EXPANSION_MATURE, DECAY (retour progressif), UNKNOWN (données ou
désaccord entre mesures).
Transitions (conditions qualitatives ; les seuils numériques
relèvent du préenregistrement de l'étude, pas de ce document) :
- NORMAL -> CONTRACTION : score de volatilité désaisonnalisée
  durablement bas, qualité de données normale (sinon UNKNOWN).
- CONTRACTION -> TRANSITION : statistic de détection franchit son
  niveau d'alerte, spread encore exécutable.
- TRANSITION -> EXPANSION : persistance confirmée sur plusieurs
  intervalles et classification (graduelle vs saut).
- EXPANSION -> EXPANSION_MATURE : déplacement déjà réalisé proche
  des expansions historiques complètes, ou efficacité qui retombe.
- EXPANSION/MATURE -> DECAY : volatilité en reflux confirmé.
- DECAY -> NORMAL : retour dans la distribution ordinaire.
- Tout état -> UNKNOWN : trou de données, spread aberrant,
  désaccord RV/estimateurs de contrôle ; UNKNOWN impose l'abstention.
- Tout état -> CONTRACTION/NORMAL selon les scores, sans mémoire
  de « trade » : la machine décrit le marché, elle ne gère pas de position.
Hystérésis obligatoire (seuils d'entrée et de sortie différents)
pour éviter l'oscillation d'état à chaque barre ; durée minimale
par état à définir dans l'étude.
