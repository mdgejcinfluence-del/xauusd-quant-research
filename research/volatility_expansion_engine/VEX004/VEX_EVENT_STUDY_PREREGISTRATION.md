# PRÉENREGISTREMENT — ÉTUDE D'ÉVÉNEMENTS VEX-004 (FIGÉ AVANT TOUT CALCUL DE RÉSULTAT)
Enregistré dans le registre du projet AVANT l'exécution. Test de
multiplicité consommé : n°130 (les n°128/129 restent réservés à
PANEL-C1/RSI2, non lancés). Étude descriptive du phénomène,
PAS une stratégie : aucune direction imposée, aucun ordre simulé.
## Données
Barres M1 bid/ask XAUUSD du dépôt : 34 fichiers mensuels,
1196640 lignes, mois présents : 2021-01→05, 2022-01→03,
2023 complet, 2024-01→03, 2025-01→05, 2026-01→05 (trous inter-mois
assumés ; aucun calcul ne traverse un trou > 10 minutes).
Fuseau des timestamps : NON confirmé (traité comme heure enregistrée,
jamais converti silencieusement). Voir DATA_QUALITY_AUDIT.
## Construction (tous paramètres figés ici)
- Barres M5 : prix médian (bid+ask)/2 ; spread de barre = médiane M1.
- Rendements log sur médian M5.
- RV60 : racine de la somme des carrés des 12 derniers rendements M5 (en bp).
- BV60 : variation bipuissante sur la même fenêtre (composante continue).
- Part de sauts = max(0, RV²−BV²)/RV² ; « saut-dominant » si > 0,5.
- Désaisonnalisation WALK-FORWARD : profil = médiane de RV60 du même
  créneau de 5 minutes sur les 60 jours précédents (jour courant exclu,
  minimum 10 observations sinon pas de score). Score = RV60/profil.
- Percentile conditionnel : rang du score dans les 20 jours précédents.
## Détecteurs comparés (mêmes données, mêmes événements de référence)
- SEUIL SIMPLE : alarme au franchissement haussier du score 2,0.
- CUSUM (Page) : sur z = log(score), S = max(0, S + z − 0,25), alarme S > 1,0.
- Référence hors ligne (étiquetage seulement) : premier bar d'un
  groupe où score ≥ 2,0. Délai = barres référence→alarme ;
  fausse alerte = alarme sans référence dans les 12 barres suivantes ;
  manqué = référence sans alarme dans les 12 barres.
- Période de réfraction : 12 barres (1 h) après chaque alarme.
## Excursions (primaire NON directionnel)
Horizons 15/30/60/120/240 min après alarme : amplitude restante
(max−min)/prix en bp ; |mouvement clôture| ; part de sauts à
l'alarme ; temps de retour du score < 1,0 (maturité/décroissance).
Secondaire directionnel (étiqueté tel) : mouvement signé dans le
sens du rendement cumulé pré-alarme — rapporté séparément.
## Coûts (mesurés, pas inventés)
Spread à l'alarme (bp, données bid/ask) ; distribution par état et
créneau ; amplitude restante nette = amplitude − spread à l'alarme,
puis scénarios de slippage ÉTIQUETÉS 0,5 / 1 / 2 bp (sensibilité).
## Découpage et décision
Développement = fichiers 2021-2023 ; Évaluation = 2024-2026
(aucun paramètre ajusté sur l'évaluation ; les paramètres ci-dessus
sont figés par ce document). Stabilité : par année, créneau horaire,
intensité, part de sauts.
Critère Q1 (figé) : une amplitude exploitable EN PRINCIPE existe si,
en évaluation, l'amplitude restante médiane à 2 h ≥ 3× le spread
médian à l'alarme. Ce critère ne dit rien d'une rentabilité (pas de direction).
Critère Q2 : le détecteur retenu est celui au meilleur compromis
(délai médian, fausses alertes) en évaluation, complexité comptée :
à délai égal (±2 barres), le plus simple gagne.
Critère Q3 : stabilité si le signe des conclusions Q1/Q2 est le
même en développement et en évaluation et dans ≥ 3 années sur 5.
Tout écart à ce protocole = amendement documenté, jamais silencieux.
