# Audit des ticks bruts HFM (Phase A)
Source unique: 48 parquets journaliers MA-048 (2026-09-24 a
11-30). Timestamps convertis en datetime64[ns] avant tout
calcul (piege ms/ns MA-059/060 verifie). Couverture fenetres:
85/85 invisibles et 103/103 detectables exploitables (>=5
ticks dans [T-60s, T)); temoins 1 402/1 432 exploitables (30
fenetres trop pauvres exclues et documentees dans le
manifeste). Qualite par jour (tick_audit_by_day.csv):
21142571 ticks au total sur 48 jours;
doublons d'horodatage, spreads negatifs et bid nuls comptes
jour par jour dans le fichier compagnon. Aucune source
Dukascopy dans cette mission: le decalage de -3 h ne
s'applique pas. XAUUSDc HFM = flux natif des entrees copiees:
correspondance entree/flux directe, sans alignement externe.
Resolution reelle: intervalles inter-ticks mesures (features
dt_median/dt_std), pas d'agregation minute prematuree.