# IC002_DATA_AUDIT — audit des données (avant tout calcul d'événement)
Même corpus que FA-002 (audit chiffré : FA002/results/data_audit.json,
1 196 640 lignes M1 bid/ask, 34 mois non contigus 2021-01→2026-05,
239 328 barres M5 reconstruites, barres figées 24–43 %/mois, spread M1
médian mensuel 1,5–2,5 bp, p90 jusqu'à 10,3 bp, fuseau NON confirmé).
Spécificités IC : la fenêtre d'impulsion (30 min) et la volatilité de
référence (60 min passées) exigent 18 barres M5 antérieures dans le
même segment continu (trou > 10 min = rupture) ; les débuts de segment
sont donc inéligibles, jamais complétés. Les barres figées gonflent
les déplacements nuls : un déplacement nul donne ER indéfini (somme
des |rendements| = 0) → barre inéligible, déclarée, jamais imputée.
Tick volume absent des fichiers et de toute façon PARTIEL (CFD) :
exclu. Order flow signé et carnet : absents — définitions prix seuls.
