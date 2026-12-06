# RAPPORT DE TESTS (exécutés, pas déclarés)
Suite : VEX006/tests/test_vex.py — **20 tests, 20 passés** (pytest,
0,22 s). Familles : formules (RV/BV/sauts/profil/percentiles),
données (doublons, spread, trous), machine à états (interdites,
récupération), anti-fuite (troncature : les états sur la partie
commune sont identiques avec ou sans le futur), déterminisme
(double exécution → journaux JSONL identiques), saisonnalité pure
(0 événement), zéro-volatilité mesurée, absence de capacité d'ordre.
