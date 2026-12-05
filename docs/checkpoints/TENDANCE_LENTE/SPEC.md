# FICHE TENDANCE LENTE — spécification figée AVANT calcul (2026-12-05)
Compte PERSONNEL (pas un challenge). Aucune optimisation.
AVERTISSEMENT D'INDÉPENDANCE : la famille MA200 + vol cible a déjà
été testée sur ces mêmes données USTECH D1 2012-2026 (TREND-113,
PROPFIRM-114, AB-118, portefeuilles 115-117, edge_finder Phase 2 :
verdict « non concluant »). Ce test N'EST PAS hors échantillon et
ne pourra pas conclure « prouvé » : au mieux « non concluant »
cohérent avec l'historique.

Règle unique (par marché, USTECH puis US500 séparément) :
- Signal à la clôture du jour t : LONG si close(t) > MA200(t),
  sinon poids 0. Position appliquée au rendement de t+1 (aucun futur).
- Poids cible : w = min(1 ; 0,10 / vol_réalisée_20j annualisée),
  vol = écart-type des rendements log sur 20 j × racine(252),
  calculée à t. Aucun levier > 1, aucun short.
- Rebalancement : à la clôture, seulement si |w_cible − w_actuel| >
  10 % × max(w_cible, w_actuel) (seuil RELATIF de 10 %, convention
  d'exécution déclarée ici avant calcul) ; les passages 0↔positif
  sont toujours exécutés immédiatement.
- Coûts de transaction : 2 bp et 6 bp du notionnel ÉCHANGÉ à chaque
  rebalancement (scénarios).
- Financement CFD long : 3 %, 5 %, 7 % par an, appliqué chaque jour
  de détention au notionnel exposé (taux/252), scénarios déclarés
  (swap réel jamais reçu : ce ne sont pas des mesures broker).
- Comparaison : buy & hold du même marché, poids 1 permanent, NET
  du même financement (exposition 100 %), coût d'achat initial au
  même scénario bp.
- Données : D1 projet 2012→2026-08 (Dukascopy), prolongées
  2026-09→2026-12-05 en D1 construit depuis les barres M1 RTH
  collectées (clôture = dernière barre RTH). Marchés déjà lus :
  déclaré ci-dessus.
- Sorties : tableau annuel (dont 2015-16, 2018, 2020, 2022), pire
  période sous l'eau (mois), nombre de changements de position,
  comparaison nette de financement vs buy & hold net.
