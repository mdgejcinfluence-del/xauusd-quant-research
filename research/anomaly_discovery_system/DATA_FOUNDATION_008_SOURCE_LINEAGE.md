# DATA_FOUNDATION_008 — Lignée (ADS-001)
Corpus A: terminal/export inconnu -> fichiers mensuels du depot -> audits META-001/STR-002 (UTC etablie ER-002). Rupture de lignee: outil d'export et type de compte inconnus.
Corpus B: source premiere inconnue -> (probable transit Kaggle du compte du programme, non prouve) -> 7 fragments Parquet a la racine -> flux joint ADS-001 (hash dans pipeline_report.json) -> H1 derive (DERIVED) -> catalogue exploratoire ANOM-000001..27.
Corpus C: Dukascopy -> collecteur MA-EDGE-02 -> Parquet journaliers + COLLECT_MANIFEST.json -> controles qualite du depot.
Regle: toute anomalie de la bibliotheque cite data_hash + corpus + statut de qualite; une anomalie ne change jamais de corpus silencieusement.
