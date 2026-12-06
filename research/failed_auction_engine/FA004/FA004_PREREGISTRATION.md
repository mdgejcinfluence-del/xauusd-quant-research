# FA004_PREREGISTRATION — ACCEPTATION TEMPORELLE ÉCHOUÉE & REVISITE MULTI-JOURS (FIGÉ AVANT TOUT CALCUL)
Version FA004-1.0 — commit Git et hashes SHA-256 au registre chaîné
AVANT exécution. Test de multiplicité consommé : **n°134** (une
hypothèse principale + une secondaire déclarée ; 130 VEX-004, 131
FA-002, 132 IC-002, 133 MRE-001 ; 128/129 réservés PANEL-C1 gelé).
Nature descriptive : aucun ordre, aucune stratégie simulée en
portefeuille. Le « fade » ci-dessous est la mesure de trajectoire
héritée de FA-002, reprise à périmètre exact comme contrôle.

## Hypothèses
PRINCIPALE : après un franchissement sans acceptation temporelle
(groupe B), la trajectoire diffère de celle du simple franchissement
réintégré (groupe A) — l'absence de construction au-delà du niveau
porte une information que la réintégration seule ne contient pas.
NULLE : B ne discrimine pas (même distribution que A aux incertitudes près).
SECONDAIRE (séparée, ne peut pas sauver la principale) : les zones B
sont revisitées sous 1–6 jours présents plus souvent que les zones C
(acceptées). L'allégation praticienne « ~75 % sous 5–6 jours » est
une affirmation à vérifier, PAS un seuil de réussite.

## Protocole figé
Données et découpage : corpus FA-002 (DEV 2021→2023-12, VAL
2024-01→04, OOS 2025-01→2026-05 ; segments continus, trous >10 min
jamais traversés). Définitions : FA004_EVENT_DEFINITIONS.md (niveau
veille ex ante ; fenêtre 12 barres ; B = réintégration avec
closes_beyond ≤ 2 ; C = closes_beyond ≥ 6 sans réintégration).
Mesures axe principal (groupes A, B, C) : mouvement fade net
exécutable (entrée ouverture suivante, bid/ask des deux côtés) et
brut (mid) aux horizons figés 5/15/30/60/120 min ; MFE/MAE ;
invalidation 24 barres ; primaire de verdict = médiane du net120
en OOS. Médianes, quantiles, parts ; IC95 par bootstrap par GRAPPES
DE JOURS (graine 20261206, 2000 tirages) — indépendance non supposée.
Coûts : spread payé via prix exécutables ; commission inconnue non
inventée ; slippage scénarios HYPOTHÉTIQUES 0/0,5/1/2 bp.
Sessions en heure enregistrée ; VEX (moteur validé, non modifié) en
étiquette contextuelle à la confirmation ; annonces : proxy spread
à la confirmation > 5 bp seulement (pas de calendrier, comme FA-002).
Axe secondaire : taux de revisite offsets 1–6 jours présents, B vs C ;
premier contact ; dépassements sans contact ; délai médian ; IC de la
différence par bootstrap par grappes de jours. Événements sans 6 jours
présents observables : exclus des taux, comptés.
Anti-fuite : troncation (200 événements, redétection sur séries
tronquées à la confirmation) ; replay intégral à hash identique ;
assertion niveaux strictement de la veille.

## Critères de décision FIGÉS (axe principal)
Q1 fréquence : ≥ 50 événements B mesurés en OOS.
Q2 discrimination : médiane net120(B, OOS) − médiane net120(A, OOS)
   ≥ +2,0 bp (≈ l'ordre du spread aller-retour médian payé : en
   dessous, la « discrimination » est économiquement invisible) ET
   médiane net120(B, OOS) > médiane net120(C, OOS).
Q3 exploitabilité : médiane net120(B, OOS) > 0 ET part positive ≥ 50 %.
Q4 coûts : Q3 tient sous slippage hypothétique +1 bp.
Q5 stabilité : médiane net120(B) > 0 en 2025 ET en 2026 (OOS) ;
   signe DEV(B) non inverse significatif (IC grappes).
Critère secondaire figé : revisite B(≤6 j) − revisite C(≤6 j) ≥ +10
points avec borne basse de l'IC95 grappes de la différence > 0.
## Cartographie de verdict FIGÉE
- Q1–Q5 vrais → READY_FOR_TECHNICAL_DESIGN.
- Q2 faux → fermeture : si le critère secondaire est vrai,
  DESCRIPTIVE_CONTEXT_ONLY (revisite conservée comme information
  descriptive sans autorité) ; sinon **FAMILY_CLOSED** (critère de
  fermeture du mandat : plus aucune définition/seuil/horizon nouveau
  pour chercher un positif dans cette famille).
- Q2 vrai, Q3 faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE.
- Q4 ou Q5 faux seuls → RESEARCH_INCONCLUSIVE.
- Q1 faux → RESEARCH_INCONCLUSIVE, sauf cause données démontrée →
  BLOCKED_BY_DATA_LIMITATIONS.
Tout écart = amendement écrit, daté, commité, jamais silencieux.
