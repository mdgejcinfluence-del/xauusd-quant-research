# ER002_STATISTICAL_POWER — puissance atteignable, calculée AVANT de fixer l'hypothèse
ÉCHELLE DE BRUIT (descriptive, non signée, calculée dans cette mission) : l'écart absolu médian sur 120 min mesuré à 15:30 UTC un jour de semaine vaut 14,8 bp ; l'écart-type des mouvements absolus 120 min est ~27 bp (l'écart-type signé est du même ordre). Spread médian du corpus ~1,95 bp, p90 6,7 bp : un aller-retour exécutable coûte plusieurs bp avant slippage.
FORMULE : différence de moyennes événements (n1) vs témoins appariés (n2 = 3·n1), α = 5 % bilatéral, puissance 80 % → effet minimal détectable MDE ≈ 2,8 · σ · √(1/n1 + 1/n2).
| σ (bp) | n év = 34 | n év = 68 | n év = 102 |
|---|---|---|---|
| 20 | 11,1 bp | 7,8 bp | 6,4 bp |
| 25 | 13,9 bp | 9,8 bp | 8,0 bp |
| 30 | 16,6 bp | 11,8 bp | 9,6 bp |
LECTURE : par catégorie seule (NFP ou CPI, n ≈ 34), seul un effet ≥ ~12-17 bp serait détectable — supérieur à tout effet post-digestion plausible après coûts. En PÉRIMÈTRE REGROUPÉ (NFP + CPI, n ≈ 60-68), le MDE tombe à ~8-12 bp : encore grand, mais non absurde pour une question de STRUCTURE de trajectoire (continuation vs retournement en % d'impulsions, métriques moins bruitées que le rendement moyen). Les tests sur proportions (taux de continuation) ont une puissance comparable : détecter 60 % contre 50 % exige ~90 impulsions par groupe.
CONCLUSION DE PUISSANCE : `STATISTICAL_POWER_INSUFFICIENT` pour toute hypothèse PAR CATÉGORIE et pour tout effet moyen < ~8 bp ; puissance LIMITE mais non nulle pour UNE hypothèse regroupée unique, à métrique principale simple, sans sous-découpages (année, session, signe de surprise) présentés comme confirmatifs. Le hors-échantillon historique disponible (mois 2026 : ~10 événements) est symbolique : la vraie validation devra être le FORWARD daté (chaque publication future), ce qui doit être écrit dans le préenregistrement.
