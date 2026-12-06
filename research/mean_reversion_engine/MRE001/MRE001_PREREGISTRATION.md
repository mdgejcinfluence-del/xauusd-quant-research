# MRE001_PREREGISTRATION — MEAN REVERSION ENGINE (FIGÉ AVANT TOUT CALCUL DE PERFORMANCE)
Version MRE001-1.0 — commit Git et hashes SHA-256 au registre chaîné
AVANT exécution. Test de multiplicité consommé : **n°133** (130 VEX-004,
131 FA-002, 132 IC-002 ; 128/129 réservés PANEL-C1/RSI2 non lancés).
DÉCLARATION DE NON-INDÉPENDANCE : H1 est en partie générée par les
résultats FA-002/IC-002 sur ces mêmes données. Les résultats négatifs
antérieurs ne sont PAS recyclés comme preuve positive ; MRE-001 vaut
par son protocole propre, et son verdict portera cette réserve.
RÈGLE ANTI-DUPLICATION (imposée par le mandat) : il ne suffit pas que
« les impulsions ralentissent ». Le candidat doit montrer que la
sélection par distance à la référence apporte une information
économiquement exploitable NOUVELLE : critères Q2 et Q7 ci-dessous,
avec sous-ensemble « MRE sans impulsion IC à ±12 barres » préenregistré.

## Protocole figé
Données/découpage : identiques FA-002/IC-002 (DEV 2021→2023-12,
VAL 2024-01→04, OOS 2025-01→2026-05 ; segments continus ; rien d'ajusté).
Définition primaire unique : MRE001_EVENT_DEFINITIONS.md (référence =
moyenne des 12 clôtures mid passées ; z = déviation/σ passée ; événement
|z| ≥ 2,0 ; fade ; réfraction 12 barres). Secondaire descriptive :
ancre de session, jamais substitut.
Mesures : horizons figés 5/15/30/60/120 min après détection ; entrée
ouverture suivante prix exécutables sens fade ; net signé, brut mid,
MFE/MAE, temps au retour à la référence, part de retours à la référence
sous 120 min, part d'invalidations (extension +1σ sous 120 min).
Primaire de verdict : médiane du net à 120 min en OOS.
Coûts : spread payé des deux côtés via prix exécutables ; commission
inconnue non inventée ; slippage scénarios HYPOTHÉTIQUES 0/0,5/1/2 bp.
Statistiques : médianes, quantiles, parts ; IC95 par bootstrap par
GRAPPES DE JOURS (graine 20261206, 2000 tirages) ; par année obligatoire.
Contrôles : témoins ordinaires appariés (0,5 ≤ |z| < 1,0) ; comparaison
IC-002 (chevauchement des événements à ±12 barres ; sous-ensemble
MRE-sans-IC préenregistré) ; étiquette VEX à la détection (moteur validé).
Sessions en heure enregistrée ; annonces : proxy spread > 5 bp seulement.
Anti-fuite : troncation (200 événements), replay à hash identique,
assertion référence/σ strictement passées.

## Critères de décision FIGÉS
Q1 fréquence : ≥ 100 événements MRE en OOS.
Q2 nouveauté vs ordinaire : médiane net120 OOS des MRE > celle des
témoins appariés.
Q3 mécanisme : part de retours à la référence sous 120 min > part
d'invalidations sous 120 min, en OOS.
Q4 reste : médiane net120 OOS > 0 ET part positive ≥ 50 %.
Q5 coûts : Q4 tient sous slippage hypothétique +1 bp.
Q6 stabilité : médiane net120 > 0 en 2025 ET en 2026 ; signe DEV
non inverse significatif.
Q7 nouveauté vs IC : le sous-ensemble MRE-sans-impulsion-IC (±12 barres)
a une médiane net120 OOS > 0 ; sinon l'effet est porté par le
recyclage d'IC → DUPLICATE.
Cartographie FIGÉE :
- Q1–Q7 vrais → READY_FOR_TECHNICAL_DESIGN.
- Q1–Q6 vrais, Q7 faux → DUPLICATE.
- Q4 faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE (si Q1 vrai).
- Q5 seul faux → PHENOMENON_PRESENT_NOT_ECONOMICALLY_EXPLOITABLE.
- Q6 faux avec Q4–Q5 vrais → RESEARCH_INCONCLUSIVE.
- Q1 faux → RESEARCH_INCONCLUSIVE sauf cause données → BLOCKED_BY_DATA_LIMITATIONS.
READY_FOR_LIMITED_PROTOTYPE seulement si Q1–Q7 vrais mais un mode
d'échec documenté exige un prototype pour trancher.
Aucun ajustement après lecture ; tout écart = amendement daté commité.
