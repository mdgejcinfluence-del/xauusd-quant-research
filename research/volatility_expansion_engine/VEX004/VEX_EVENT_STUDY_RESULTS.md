# RÉSULTATS DE L'ÉTUDE D'ÉVÉNEMENTS (protocole figé, registre 779)
Données : 239 328 barres M5 construites depuis 1 196 640 barres M1
bid/ask (34 mois non contigus) ; score disponible sur 98,1 % des barres.
Développement 2021-2023 : 825 événements de référence ;
Évaluation 2024-2026 : 703 (aucun paramètre ajusté dessus).
## Réponses aux trois questions bloquantes
Q1 — Reste-t-il du mouvement après détection ? OUI en amplitude
non directionnelle : après une alarme « seuil », l'amplitude
restante médiane atteint 29 bp à 1 h et
42 bp à 2 h en évaluation (critère figé ≥ 3× le
spread médian à l'alarme : 1.71 bp → critère REMPLI).
MAIS le |mouvement de clôture| médian à 2 h n'est que de
~13-23 bp selon l'année : l'essentiel de l'amplitude est un
aller-retour, pas un déplacement capturable sans direction.
L'étude ne démontre AUCUNE rentabilité : elle démontre un
phénomène (de la volatilité persiste après détection), ce qui
était la question posée.
Q2 — CUSUM ou seuil simple ? Avec les paramètres figés, CUSUM
déclenche 3 fois plus d'alarmes (4008 contre 1302 en
évaluation), dont la majorité sans événement de référence dans
les 12 barres (3296 « fausses alertes » au sens du protocole),
pour un délai médian de 5 barres là où le seuil est à 0 PAR
CONSTRUCTION (la référence est définie par son franchissement :
biais de comparaison déclaré, voir CUSUM_VS_SIMPLE_THRESHOLD).
Verdict du critère figé : le SEUIL SIMPLE est retenu comme
détecteur principal ; CUSUM reste un candidat à reparamétrer
dans une étude future, pas un composant validé.
Q3 — Stabilité : l'amplitude restante à 2 h (seuil) est positive
et du même ordre chaque année (25 à 52 bp, croissante avec le
régime de prix récent) ; les conclusions Q1/Q2 ont le même signe
en développement et en évaluation → critère de stabilité REMPLI
pour le phénomène, avec la réserve période ci-dessous.
## Faits mesurés annexes
- Part de sauts médiane à l'alarme ≈ 0,11 : la majorité des
  expansions détectées sont graduelles (diffusion), pas des sauts.
- Retour du score sous 1,0 : médiane 25 barres (dev) /
  62 barres (éval) — les expansions récentes durent plus longtemps.
- Spread à l'alarme médian ≈ 1,7-1,9 bp ; spread par créneau :
  stable ~1,8-2,0 bp sauf 21h-23h (heure enregistrée) à 2,3-3,6 bp
  (creux de liquidité mesuré, cohérent avec XAUUSD_EVIDENCE_AUDIT).
- Contre-intuition mesurée : le spread médian en bp est PLUS
  FAIBLE pendant les expansions (1.81 bp) qu'au calme
  (4.23 bp) — parce que les expansions surviennent aux
  heures liquides et que le spread en bp baisse quand le prix monte.
  Le veto coûts reste nécessaire (quantiles extrêmes, slippage
  inconnu), mais l'hypothèse « le spread explose toujours pendant
  l'expansion » est RÉFUTÉE sur ces données en médiane.
Limites : fuseau non confirmé ; M5 approché depuis M1 ; mois non
contigus ; la référence « score ≥ 2 » est une convention d'étude.
