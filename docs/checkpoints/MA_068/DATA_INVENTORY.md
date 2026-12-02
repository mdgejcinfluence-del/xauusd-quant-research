# Inventaire des donnees (2026 uniquement)
Source externe: Dukascopy datafeed XAUUSD (.bi5 horaires,
bid/ask, UTC) — 34 497 033 ticks collectes jour par jour du
2026-01-01 au 2026-09-30, grilles 1 s par mois (empreintes
SHA-256 dans 2026_DATASET_MANIFEST.json; grilles regenerables
par ma068_month_pipeline.py, non stockees dans git).
Inventaire historique valide avant reprise (janv.-22 juin,
data_inventory_external.csv) conserve tel quel; inventaires
mensuels de reprise: inventory_2026-MM.csv. Trous documentes
jour par jour (jours a 0 tick = week-ends et trous reels,
aucune interpolation). Source HFM: parquets MA-048
(2026-09-24 a 11-30, dataset Kaggle prive) + artefacts
MA-045/059. Decembre 2026: aucune donnee supposee.
Timestamps: externe = UTC; HFM = heure serveur (voir
chevauchement). Aucun tick 2023-2025 ni 2010-2019 utilise.