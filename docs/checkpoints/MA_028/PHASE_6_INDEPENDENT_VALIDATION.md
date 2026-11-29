# Phase 6 — Validation independante et fuites
Registre des fenetres (VALIDATION_WINDOW_REGISTRY.csv): janvier-
fevrier = validation retrospective inversee de SEL-VOL1/SEL-INT1 et
diagnostics REF-STOP; mars-septembre = decouverte SEL-VOL1/SEL-INT1
et mesure des references; octobre-novembre = fenetre du releve reel
(donnees de marche Dukascopy partielles, deja utilisees pour
l alignement du bot). CONCLUSION: aucune fenetre 2026 restante n est
a la fois certifiee, inutilisee et suffisante: AUCUNE validation
independante nouvelle n est possible sans donnees nouvelles; elle
n est pas inventee. Fuites temporelles: auditees dans le code —
indicateurs sur barres cloturees, execution a la barre de decision,
censure des trous >10min et des paniers de fin de periode (ouverts =
latents, jamais realises). Aucune fuite detectee.