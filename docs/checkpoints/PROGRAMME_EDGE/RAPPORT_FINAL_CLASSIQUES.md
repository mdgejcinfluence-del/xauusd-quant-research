# CLASSIQUES 121-123 — RAPPORT FINAL
Spec figée `754c1f50` (registre 735). Paramètres des publications
d'origine, aucun réglage. Test final lu une seule fois.

| Stratégie | Dev (esp./j, Sharpe) | Val | Test | Total | PF épisodes | B&H (Sharpe) |
|---|---|---|---|---|---|---|
| S1 Momentum temporel 252j | −0,00004 / −0,17 | −0,00001 / −0,03 | +0,00002 / +0,07 | −8,4 %, Sharpe −0,05, DD −31,8 % | 0,95 | +180 %, 0,66 |
| S2 Dual momentum mensuel | +0,00010 / +0,20 | +0,00007 / +0,11 | +0,00028 / +0,50 | +43,9 %, Sharpe 0,25, DD −29,3 % | 4,13* | +270 %, 0,69 |
| S3 Paires USTECH/US500 | −0,00014 / −1,10 | −0,00025 / −1,08 | −0,00015 / −0,90 | −32,9 %, Sharpe −1,01, DD −34,4 % | 0,29 | +265 %, 0,84 |

*S2 : PF sur 4 « épisodes » seulement (le poids ne repasse presque
jamais par zéro, les sélections mensuelles se soudent) — chiffre
non interprétable, signalé plutôt que maquillé.

Détails qui comptent :
- **S1 (Moskowitz)** : le signe du rendement 12 mois, appliqué en
  quotidien avec cible de vol, perd de l'argent sur 2012-2026
  (total −8 %) là où le buy & hold fait +180 %. Par marché au test :
  indices positifs (DAX Sharpe 0,50), USDJPY catastrophique
  (−31 %, Sharpe −0,89) — le momentum temporel sur le yen est le
  principal puits. La version publiée incluait 58 contrats à terme
  diversifiés et un levier différent ; sur 4 marchés corrélés, elle
  ne survit ni aux frais de rotation quotidienne ni au change.
- **S2 (Antonacci)** : la seule positive sur les trois segments
  (test : Sharpe 0,50, meilleur segment) — mais Sharpe total 0,25
  contre 0,69 pour le buy & hold, rendement +44 % contre +270 %.
  Elle fait exactement ce qu'elle promet (moins de risque,
  DD −29 % contre −32 %) en capturant une fraction faible de la
  prime. p = 0,41 : indiscernable du bruit au seuil corrigé.
- **S3 (Gatev)** : rejet franc et instructif — le spread
  USTECH/US500 n'est pas stationnaire sur 2012-2026 : le Nasdaq a
  structurellement surperformé le S&P pendant 14 ans, donc « vendre
  l'écart à z>2 » revient à shorter le gagnant structurel
  (−33 %, Sharpe −1,0, les 36 trades perdent méthodiquement).
  L'hypothèse de retour à la moyenne des deux indices est fausse
  sur cette période, et aucun seuil ne la répare (non testé, par
  discipline).

## Verdict (critère figé : segments > 0, PF ≥ 1,3, Sharpe > B&H, DD < B&H, p < 0,05/123)
- S1 : **REJETÉE** (espérance négative en dev/val, Sharpe < B&H, p = 0,95).
- S2 : **REJETÉE** (Sharpe 0,25 < 0,69 du buy & hold, p = 0,41 — malgré trois segments positifs).
- S3 : **REJETÉE** (négative partout, t = −2,15 dans le mauvais sens).

Les trois classiques rejoignent les 120 tests précédents : sur
ces marchés et cette période, le buy & hold équipondéré (Sharpe
0,66-0,84) bat toutes les stratégies testées en rendement ajusté,
sauf le filtre MA200 du test 113 en ratio rendement/DD. Aucune
variante des classiques ne sera testée (changer 252j en 200j
serait retomber dans la suroptimisation). Démo uniquement.
