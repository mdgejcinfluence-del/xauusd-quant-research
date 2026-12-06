# VALIDATION DE LA MACHINE À ÉTATS
Tests : transitions interdites (UNKNOWN→EXPANSION, NORMAL→EXPANSION
sans TRANSITION) lèvent une erreur ; récupération UNKNOWN→NORMAL
uniquement ; cycles complets observés sur données réelles
(NORMAL→TRANSITION→EXPANSION→EXPANSION_MATURE→DECAY→NORMAL,
TRANSITION→NORMAL sur non-confirmation, passages UNKNOWN tracés).
Le défaut « épisode jamais clos via DECAY→CONTRACTION » a été
trouvé par cette validation (comptage contre l'étude) et corrigé.
