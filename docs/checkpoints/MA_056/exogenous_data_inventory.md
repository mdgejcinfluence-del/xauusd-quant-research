# Inventaire des donnees exogenes du depot
Le depot contient un vrai pack exogene (reports/meta_alpha/
exogenous/, certifie, point-in-time propre: jointure sur
available_at_utc, jamais reference_date): 28 series exposees —
dollar broad (DXY proxy), EURUSD, USDJPY, taux 10 ans et 2 ans,
taux reel DFII10, VIX, GVZ, SPX, WTI, COMEX GC/SI daily, COT or
hebdomadaire, evenements FOMC (81), et 10 series macro PIT
(CPI, PCE, payrolls, chomage, ICSA, taux Fed, GDP). MAIS: toutes
s'arretent entre decembre 2019 et le 19 janvier 2020, et toutes
sont JOURNALIERES (ou hebdo/evenementielles) — aucune serie
intraday 1m/5m/15m/60m. Couverture mesuree par programme sur les
330 cycles MA-055: 0/28 series. Les packs OOS (2020-2023) et
HOLDOUT (>2023) existent sur Kaggle en metadonnees seules,
SCELLES par gouvernance: ils n'ont pas ete ouverts, et leur
contenu documente est de toute facon journalier — inutilisable
pour des features 5/15/60 minutes et pour un filtre d'activation
intraday. Le calendrier macro horodate complet (CPI/NFP/PPI
avec heures de publication) n'existe que pour 2010-2020 au mieux
(PHASE23A: timestamps verifiables, consensus non libre).