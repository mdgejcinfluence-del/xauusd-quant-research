# MRE001_DATA_AUDIT — données (réutilisation auditée FA-002/IC-002)
Corpus identique : 34 mois M1 bid/ask, 1 196 640 lignes, 239 328 barres
M5, mois 2021-01→2026-05 non contigus, fuseau non confirmé, barres
figées 24–43 %/mois, spread médian 1,5–2,5 bp (p90 ≤ 10,3 bp).
VWAP : NON calculable honnêtement — aucun volume dans les fichiers
barres, et le tick volume CFD serait de toute façon un PARTIEL, jamais
le volume centralisé (règle permanente). La référence primaire est
donc une ancre de PRIX (moyenne des clôtures mid passées), déclarée
comme telle ; aucune étiquette « VWAP » ne sera utilisée.
Éligibilité MRE : référence et σ exigent 13 barres M5 antérieures dans
le segment continu ; débuts de segment et trous exclus, jamais imputés.
Annonces : pas de calendrier fiable → proxy spread dégradé > 5 bp,
comme FA-002/IC-002. Données suffisantes pour la question prix/spread.
