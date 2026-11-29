# Reproductibilite
Manifeste: SOURCE_SHA256_66_PARTITIONS.json (checkpoint MA_021).
Scripts: ci_tools/ma021_kaggle_audit.py (listing, SHA-256, couverture)
et ci_tools/ma021_backtest.py (importe simulate/resume de
final_backtest_2026_ci.py, protocole seq572) via
.github/workflows/ere_ma021.yml, run 46233839073. Sorties:
PARTITION_INTEGRITY.csv, SOURCE_SHA256_VERIFICATION.csv,
HOURLY_COVERAGE_2026.csv, COVERAGE_2026_SUMMARY.json,
BACKTEST_A/B/C/D_2026/, BACKTEST_CERTIFIED_SUMMARY.json.