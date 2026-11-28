# Reproductibilite
Scripts: ci_tools/trader003_execution_recon.py (MA-019),
trader003_discrimination.py (MA-017/018, parametres documentes),
ma018_collect.py + ma018_verify_align.py (collecte et alignement),
trader003_timezone_trigger.py (fuseau novembre). Donnees:
trades_certified.csv; duka_2026-10-*.parquet et duka_2026-11-2*.parquet
(research/MA-EDGE-02/data); BALANCE_HISTORY.csv (MA-018). Sorties
MA-019: EXECUTION_PRICE_RECONCILIATION.csv,
BROKER_VS_DUKASCOPY_COMPARISON.csv, EXECUTION_RECON_SUMMARY.json.