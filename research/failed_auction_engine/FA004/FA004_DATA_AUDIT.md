# FA004_DATA_AUDIT — audit (avant tout calcul d'événement)
Corpus identique aux audits FA-002/IC-002/MRE-001 (fichiers originaux) :
34 mois XAUUSD M1 bid/ask non contigus, 1 196 640 lignes, 239 328
barres M5 reconstruites (≥3 minutes M1/barre), mois 2021-01→2026-05,
fuseau NON confirmé (heure enregistrée), barres figées 24–43 %/mois,
spread M1 médian 1,5–2,5 bp (p90 ≤ 10,3 bp), aucun calcul trans-trou
(>10 min). Les 34 mois ne sont PAS une série continue et ne seront
jamais présentés comme tels.
Spécifique FA-004 : l'axe secondaire exige des JOURS SUIVANTS présents
dans le corpus ; la revisite est donc mesurée sur les jours de données
présents (offsets 1–6 en jours présents, pas calendaires), et les
événements en fin de bloc mensuel sans 6 jours présents sont classés
« revisite non observable » et exclus du taux (comptés, jamais imputés).
Niveaux : prix bid M5 seuls ; TPO = temps passé par prix, jamais un
volume ; pas de carnet, pas de flux signé (FA-003, inchangé).
