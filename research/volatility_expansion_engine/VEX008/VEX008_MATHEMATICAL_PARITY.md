# PARITÉ MATHÉMATIQUE
Formules portées sans approximation : RV, BV (facteur π/2·W/(W−1)),
part de sauts bornée, médiane de profil (tri + médiane paire/impaire),
percentile par rang exact, CUSUM de journal. Tolérances définies :
mesures et scores |Δ| ≤ 1e-6 relatif (double précision des deux côtés) ;
percentiles ±1/(2N) ; décisions catégorielles (états, classes,
statuts) IDENTIQUES exigées — tout écart d'état est un défaut.
Vecteurs : VEX008_COMMON_TEST_VECTORS.json (7 scénarios, états
attendus barre par barre + événements), auto-vérifiés côté Python
par parity_harness.py. L'exécution MQL5 des vecteurs se fait via
VexParityTest.mq5 dans MT5 (non exécutable dans l'environnement
de travail) : la parité MQL5 est donc CONÇUE et outillée, pas
encore EXÉCUTÉE — voir le verdict.
Différence connue et déclarée : event_id Python = hash sha256
tronqué ; event_id MQL5 = timestamp+index (déterministe dans
chaque implémentation, formats différents entre elles) — à
unifier pendant la phase de parité exécutée (CryptEncode SHA256
existe en MQL5 ; le config_hash Python devrait alors être figé
en constante de configuration des deux côtés).
