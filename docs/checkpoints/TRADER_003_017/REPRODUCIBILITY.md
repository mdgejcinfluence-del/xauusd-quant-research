# Reproductibilite
Donnees: trades_certified.csv (SHA source consigne dans
docs/checkpoints/TRADER_003/DATA_CERTIFICATION.json); ticks
research/MA-EDGE-02/data/duka_2026-11-2*.parquet. Scripts:
ci_tools/trader003_discrimination.py (MA-017), trader003_activation_m1.py
(MA-016), trader003_activation.py (MA-015), trader003_bot_fingerprint.py
(MA-014), trader003_timezone_trigger.py (MA-013). Environnement:
/tmp/metaalpha-venv (pandas, numpy, pyarrow). Commande:
/tmp/metaalpha-venv/bin/python ci_tools/trader003_discrimination.py
Sorties: ENTRY_DECISION_REGISTER.csv, NON_ENTRY_REGISTER.csv,
DISCRIMINATION.json dans docs/checkpoints/TRADER_003_017/.