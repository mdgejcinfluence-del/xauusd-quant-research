# FA002_PREREGISTRATION — ÉTUDE D'ÉVÉNEMENTS FAILED AUCTION (FIGÉ AVANT TOUT CALCUL DE RÉSULTAT)
Version 1.0 — datée par le commit Git qui introduit ce fichier ; hash
SHA-256 du présent protocole et de `config/fa002_config.json`
enregistrés dans le registre chaîné du projet (TRIAL_LEDGER_CHAIN)
AVANT l'exécution du moindre calcul d'événement.
Test de multiplicité consommé : **n°131** (ci_tools/edge_finder/compteur_tests.json ;
les n°128/129 restent réservés PANEL-C1/RSI2 non lancés ; le n°130 était VEX-004).
Nature : étude descriptive du phénomène, PAS une stratégie. Aucun ordre
réel ou simulé de portefeuille ; les mouvements « fade » ci-dessous sont
des **mesures de mouvement disponible après confirmation**, pas des trades.

## Données (audit : FA002_DATA_AUDIT.md)
Barres M1 bid/ask XAUUSD du dépôt, 34 mois non contigus, 1 196 640 lignes.
Barres M5 agrégées (bid OHLC, ask OHLC) ; segment continu = trou ≤ 10 min ;
aucun calcul ne traverse un trou. Fuseau : heure enregistrée non confirmée.
Découpage chronologique FIGÉ (aucun mélange aléatoire) :
- DÉVELOPPEMENT : 2021-01 → 2023-12 (mois présents).
- VALIDATION : 2024-01 → 2024-04.
- HORS ÉCHANTILLON (OOS) : 2025-01 → 2026-05.
Aucun paramètre n'est ajusté sur aucune période : tous sont figés ici.
Le découpage sert uniquement à rapporter la stabilité.

## Définitions figées (détail : FA002_EVENT_DEFINITIONS.md)
PRIMAIRE FA-A : niveau = extrêmes bid M5 du jour civil précédent valide
(≥200/288 barres) ; sweep = dépassement strict intrabarre ; réintégration
= clôture repassée du bon côté sous 12 barres M5 ; confirmation = clôture
de la barre de réintégration ; invalidation = clôture au-delà de l'extrême
du sweep sous 24 barres post-confirmation ; réfraction 12 barres après
résolution, par jour/direction/niveau.
SECONDAIRE FA-B (descriptive seulement) : IB 07:00–07:59 heure enregistrée
(≥10/12 barres), sweep/réintégration identiques, candidats 08:00–21:00.
FA-C et FA-D : NON testées (FA-001), aucune chance supplémentaire.

## Mesures figées (par événement confirmé, FA-A primaire)
- Caractéristiques : heure/session (heure enregistrée : Asie 00–07,
  Europe 07–12, chevauchement 12–17, Amérique 17–21, nuit 21–24 —
  étiquettes de créneaux, fuseau non confirmé), niveau, sens, excursion
  au-delà du niveau (bp), durée sweep→réintégration, spread au candidat
  et à la confirmation (bp, mesuré ask−bid), contexte volatilité =
  amplitude M5 médiane des 12 barres précédentes (bp).
- Mouvement après confirmation, sens FADE (opposé au sweep) — mesure,
  pas recommandation : horizons 5/15/30/60/120 min (1/3/6/12/24 barres).
  Référence d'entrée = ouverture de la barre suivant la confirmation.
  Brut = prix médian (mid) ; **net = prix exécutables** (vente : entrée
  bid, sortie ask ; achat : entrée ask, sortie bid — le spread est donc
  payé des deux côtés, mesuré, jamais inventé).
  Par horizon : excursion favorable maximale (MFE), excursion défavorable
  maximale (MAE), mouvement net à la clôture d'horizon, temps jusqu'à
  MFE, retour au-delà du niveau (= échec du rejet), part d'événements
  invalidés sous 24 barres.
- Statistiques : effectifs candidats/confirmés/faux départs, taux de
  confirmation, médianes, quantiles 10/25/75/90, IC 95 % de la médiane
  par bootstrap déterministe (graine 20261206, 2000 tirages, par événement).
  Jamais la moyenne seule.
- Coûts : spread mesuré à l'entrée et à la sortie (déjà dans le net
  exécutable) ; commission broker : INCONNUE → non inventée, déclarée ;
  slippage : scénarios HYPOTHÉTIQUES étiquetés 0 / 0,5 / 1 / 2 bp
  aller-retour déduits du net. Part du mouvement absorbée par les coûts
  = (brut − net)/brut rapportée en distribution.
- Témoin (contrôle) FIGÉ : franchissements ACCEPTÉS = première clôture
  au-delà de L sans réintégration sous 12 barres ; mouvement fade mesuré
  de façon identique à partir de la clôture de la 12e barre suivant le
  premier franchissement. Même calcul, même coûts. Aucune comparaison
  « meilleurs événements vs pires périodes ».
- Annonces : aucun calendrier fiable dans le dépôt → PAS d'étiquette
  « annonce » prétendue. Proxy déclaré : spread à la confirmation > 5 bp
  = « spread dégradé » ; créneau 12:30–14:30 heure enregistrée rapporté
  comme créneau sensible PRÉSUMÉ, sans affirmation d'annonce.
- Complémentarité VEX : moteur VEX-006 validé (parité VEX-012) appliqué
  aux mêmes barres M5 mid ; événement étiqueté « avec expansion » si
  l'état VEX à la barre de confirmation ∈ {TRANSITION, EXPANSION,
  EXPANSION_MATURE}. Aucune dépendance imposée ; comparaison des
  distributions de mouvement net 120 min avec/sans, et VEX sans FA
  (événements EXPANSION VEX hors fenêtre ±120 min d'une confirmation FA).

## Tests anti-fuite obligatoires (avant publication des résultats)
1. Troncation : la détection relancée sur les données tronquées à
   l'instant de chaque confirmation reproduit candidats et confirmations
   à l'identique (échantillon déterministe de 200 événements).
2. Replay : deux exécutions complètes donnent des fichiers d'événements
   au hash identique.
3. Aucun niveau n'utilise de barre postérieure à 00:00 de son jour
   (assertion dans le code).

## Critères de décision FIGÉS (réponses aux 9 questions du mandat)
Q1 présence : ≥ 100 événements FA-A confirmés en OOS.
Q2 mouvement : médiane OOS du mouvement net exécutable à 120 min > 0 bp
  ET part d'événements à net120 > 0 ≥ 50 %.
Q3 coûts : Q2 reste vrai sous le scénario slippage hypothétique +1 bp.
Q4 stabilité : signe de la médiane net120 identique en DEV, VAL, OOS
  et dans ≥ 3 des 5 groupes annuels (2021-22, 2023, 2024, 2025, 2026).
Q5 différence VEX : rapportée descriptivement (médianes net120 avec/sans
  expansion) ; aucune direction exigée, mais une identité parfaite des
  populations classerait FA comme redondant avec VEX (DUPLICATE éventuel).
Cartographie verdict FIGÉE :
- Q1+Q2+Q3+Q4 vrais → READY_FOR_TECHNICAL_DESIGN.
- Q1+Q2 vrais, Q3 ou Q4 faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE
  si Q3 faux ; RESEARCH_INCONCLUSIVE si Q4 faux seul.
- Q1 faux → RESEARCH_INCONCLUSIVE (fréquence insuffisante) sauf si
  l'audit de données en est la cause → BLOCKED_BY_DATA_LIMITATIONS.
- Q2 faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE si Q1 vrai.
READY_FOR_LIMITED_PROTOTYPE seulement si Q1-Q4 vrais mais un mode
d'échec F1-F12 (FA-001) documenté exige un prototype pour être tranché.
Tout écart au présent protocole = amendement écrit, daté, commité,
jamais silencieux. Aucun seuil ne sera ajusté après lecture des résultats.
