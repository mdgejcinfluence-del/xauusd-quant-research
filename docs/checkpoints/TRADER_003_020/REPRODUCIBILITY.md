# Reproductibilite
Script: ci_tools/trader003_forensic.py (protocole gele seq575).
Entrees: registres MA-017/MA-018; ticks duka_2026-10-*/11-2*;
sorties: ENTRY_ANATOMY.csv (28 fiches), ENTRY_TIMELINES/ (28
chronologies), MATCHED_CONTROLS.csv (140 jumeaux), FORENSIC_SUMMARY.json.
Commande: /tmp/metaalpha-venv/bin/python ci_tools/trader003_forensic.py
Aucun parametre optimise; distances standardisees par mediane/IQR
des non-entrees de chaque fenetre.