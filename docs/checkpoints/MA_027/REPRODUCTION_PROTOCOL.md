# Protocole de reproduction REF-C
1. Recuperer les partitions 341-348 et verifier leurs SHA-256 contre
docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json.
2. Construire les barres M1 (dernier tick bid/ask par minute UTC),
filtrer 2026-03-01 a 2026-10-01 pour la fenetre de reference.
3. Executer ci_tools/ma023_backtest.py (logique simulate 'C') ou
toute implementation passant les golden tests.
4. Comparer: 4 045 paniers, +14 058bp cumules, pire flottant -136bp,
mensuels dans BACKTEST_MAR_SEP_SUMMARY.json.
5. Executer ci_tools/ma027_golden_tests.py: 5/5 PASS exiges.
Toute divergence doit etre documentee avant tout usage.