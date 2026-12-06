# IC002_PREREGISTRATION — ÉTUDE D'ÉVÉNEMENTS IMPULSE CONTINUATION (FIGÉ AVANT TOUT CALCUL DE RÉSULTAT)
Version 1.0 — datée par le commit Git introduisant ce fichier ; hashes
SHA-256 (protocole + config) inscrits au registre chaîné AVANT exécution.
Test de multiplicité consommé : **n°132** (128/129 réservés PANEL-C1/RSI2
non lancés ; 130 = VEX-004 ; 131 = FA-002).
Nature : étude descriptive. Aucun ordre, aucun portefeuille. Les
mouvements « continuation » sont des mesures après détection, pas des trades.
HYPOTHÈSE NULLE PRIORITAIRE (imposée par le mandat) : retournement ou
absence de continuation exploitable après détection.
DÉCLARATION D'INDÉPENDANCE : l'hypothèse de continuation est en partie
GÉNÉRÉE par le témoin « franchissements acceptés » de FA-002 calculé sur
CES MÊMES DONNÉES (fade −4,22 bp net120 OOS). IC-002 n'est donc PAS une
confirmation indépendante de FA-002 ; ses résultats propres, son OOS et
cette réserve seront rapportés séparément (livrable dédié).

## Données et découpage (figés)
M1 bid/ask XAUUSD du dépôt → M5 (bid/ask OHLC, ≥3 minutes M1 par barre),
segments continus (trou > 10 min = rupture, aucun calcul trans-trou).
DEV 2021-01→2023-12 ; VAL 2024-01→2024-04 ; OOS 2025-01→2026-05
(mois présents). Aucun paramètre ajusté sur aucune période.

## Définition primaire (figée ; détail IC002_IMPULSE_DEFINITIONS.md)
W=6 barres M5 ; σ sur les 12 rendements précédant la fenêtre ;
score = D/(σ·sqrt(1/2)) ; impulsion si |score| ≥ 2,0 ET ER ≥ 0,5 ;
direction = signe(D) ; disponibilité = clôture de la barre de détection ;
réfraction 12 barres. Éligibilité : 18 barres antérieures dans le segment.
Secondaires descriptives seulement : persistance intra-fenêtre,
momentum depuis 00:00 (heure enregistrée), maturité |score| ≥ 3.

## Mesures (figées)
Entrée de mesure : ouverture de la barre suivant la détection, dans le
sens de l'impulsion, prix exécutables (achat : ask ; vente : bid).
Horizons 5/15/30/60/120 min (1/3/6/12/24 barres) : mouvement net signé,
mouvement brut (mid), MFE, MAE, temps jusqu'à MFE, invalidation (retour
au prix d'origine sous 24 barres), consolidation (définition figée aux
définitions), part de continuation (net signé > 0).
Primaire de verdict : médiane du mouvement NET à 120 min en OOS.
Statistiques : médianes, quantiles 10/25/75/90, parts ; IC95 de la
médiane par BOOTSTRAP PAR GRAPPES DE JOURS (les événements d'un même
jour sont rééchantillonnés ensemble — l'indépendance n'est pas supposée ;
graine 20261206, 2000 tirages). Par année : effectifs, médiane net120,
IC grappes, spread médian à la détection ; années incomplètes déclarées.

## Coûts (figés)
Spread mesuré à la détection et incorporé par les prix exécutables
(entrée ET sortie). Commission : inconnue, non inventée. Slippage :
scénarios HYPOTHÉTIQUES étiquetés 0 / 0,5 / 1 / 2 bp aller-retour.

## Contrôles (figés)
1. Témoin construit « mouvement ordinaire » : 0,5 ≤ |score| < 1,5,
   ER ≥ 0,5, même sens relatif, apparié par session et échantillon au
   plus proche contexte de volatilité (σ), sans remise, ordre
   chronologique déterministe ; jamais à moins de 24 barres d'une impulsion.
2. Contrôle historique FA-002 DÉCLARÉ (mêmes données) : franchissements
   acceptés, fade net120 OOS −4,22 bp (FA-002 publié). Comparaison
   narrative seulement ; aucune inversion chiffrée fabriquée, aucune
   « validation indépendante » prétendue.
3. Sessions (heure enregistrée, fuseau non confirmé) : asie 00–07,
   europe 07–12, chevauchement 12–17, amerique 17–21, nuit 21–24.
   Annonces : pas de calendrier fiable → proxy « spread dégradé »
   (spread à la détection > 5 bp), étiqueté proxy, rien de plus.
4. VEX : état du moteur validé à la barre de détection ; cases
   impulsion ± expansion, expansion sans impulsion (onset EXPANSION
   VEX sans impulsion IC à ±12 barres), EXPANSION_MATURE, contradictoires
   (signe IC opposé au dernier sens VEX — VEX étant non directionnel,
   cette case est rapportée comme non applicable plutôt qu'inventée).

## Anti-fuite (obligatoires avant publication)
Troncation (200 événements échantillonnés : redétection sur données
tronquées à la détection, identité exigée) ; replay intégral à hash
identique ; assertion σ strictement antérieure à la fenêtre ; contrôle
des fenêtres glissantes par revue de code du script unique.

## Critères de décision FIGÉS
Q1 détection : ≥ 100 impulsions qualifiées en OOS.
Q2 primaire distingue : médiane net120 OOS des impulsions > médiane
net120 OOS des témoins ordinaires appariés.
Q3 continuation > retournement : part de continuation 120 min > part
d'invalidation 24 barres en OOS.
Q4 reste : médiane net120 OOS > 0 ET part positive ≥ 50 %.
Q5 coûts : Q4 tient sous slippage hypothétique +1 bp.
Q6 stabilité annuelle : médiane net120 > 0 en 2025 ET en 2026 (OOS),
et signe DEV non inverse significatif (IC grappes DEV excluant un
positif franc si OOS positif, et réciproquement).
Q7 apport VEX : rapporté ; si les impulsions sans expansion VEX ont
une médiane net120 ≤ témoins, l'apport marginal est jugé non démontré.
Cartographie verdict FIGÉE :
- Q1..Q6 vrais → READY_FOR_TECHNICAL_DESIGN.
- Q1..Q4 vrais, Q5 ou Q6 faux → RESEARCH_INCONCLUSIVE si Q6 faux ;
  PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE si Q5 seul faux.
- Q4 faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE (si Q1 vrai).
- Q2 faux avec Q4 vrai → DUPLICATE (mouvement ordinaire équivalent :
  l'impulsion n'apporte rien).
- Q1 faux → RESEARCH_INCONCLUSIVE, sauf cause données → BLOCKED_BY_DATA_LIMITATIONS.
READY_FOR_LIMITED_PROTOTYPE seulement si Q1–Q6 vrais mais un mode
d'échec documenté exige un prototype pour trancher.
Tout écart = amendement écrit daté commité, jamais silencieux.
