# Audit des sources MA-010 a MA-018 (reexamen direct)
Registres relus: trades_certified.csv (374 trades), ENTRY/NON_ENTRY
(MA-017), EXTENDED_* (MA-018), BALANCE_HISTORY.csv, DISCRIMINATION.json
des deux fenetres, manifests de collecte, scripts trader003_* et
ma018_*. Corrections verifiees: seq562 (livrables), seq568 (DST).
| Question | Etat | Preuve | Reste |
| Geometrie paniers | IDENTIFIEE | MA-010/012 | — |
| Renforcements | IDENTIFIES | 160 ajouts mesures | — |
| Liquidation | IDENTIFIEE | distances au prix moyen | — |
| Dimensionnement | EXPLIQUE | balance MA-018 (depot 01-11) | nature exacte du coefficient |
| Temporalite | IDENTIFIEE | :00/:01, fenetre 04-19h, DST | — |
| Conditions d entree | PARTIELLES | 2 fenetres, 28 episodes | variable complementaire |
| Flux broker | TESTE (MA-019) | rapprochement executions | flux tick broker inaccessible |
| Etat interne | NON IDENTIFIE | selectivite residuelle | voir INTERNAL_STATE |
| Avantage economique | NON VALIDE | Moteur I (constant) | positions ouvertes, queue |