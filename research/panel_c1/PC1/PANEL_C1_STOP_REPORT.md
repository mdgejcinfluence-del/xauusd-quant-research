# PANEL_C1_STOP_REPORT — arrêt contrôlé décidé par le fondateur

**Statut du candidat : `CANCELLED_BY_FOUNDER_METHODOLOGY_REVIEW`**
Ce statut NE signifie PAS que l'hypothèse est fausse. Il signifie que
le candidat est suspendu en attente d'une nouvelle phase de recherche
documentaire. Aucune conclusion de performance ne doit être tirée de
cette exécution interrompue, qui n'est ni un test terminé ni un test validé.

## Interruption
- Heure de l'interruption : **2026-12-06 19:11 UTC** (demande
  d'annulation GitHub Actions), run collecte v2 `47682350795` conclu
  `cancelled`. Vérification finale : aucun run PANEL-C1 actif, aucun
  processus local associé.

## Étape exacte atteinte
PANEL-C1 n'a jamais quitté la phase de **collecte de données** :
1. Préenregistrement original vérifié intact : `SPEC_PANEL_C1.json`
   sha256 `7a62cd38…` (registre seq 758) et `SPEC_PANEL_C1_AMENDEMENT1.json`
   sha256 `f6cafc33…` (registre seq 759) — hashes recalculés et
   conformes aux inscriptions le 2026-12-06 avant tout calcul.
2. Sonde de format Dukascopy D1 réalisée (commit `519edefc`,
   `PROBE_D1.json` : fichiers mensuels `BID_candles_day_1.bi5` valides).
3. Collecte v1 (un job par instrument) : annulée par timeout CI à
   120 min (run `47670103248`), **aucune donnée commise, aucun signal**.
4. Collecte v2 (par blocs instrument × période, commit `d8fee6c4`) :
   **32 des 40 blocs commisés** sur la branche avant l'annulation
   (32 CSV `D1_*` + 32 inventaires `INV_*` dans
   `docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/panel_c1_data/`).
   Blocs non commisés (jobs interrompus avant leur commit final) :
   l'essentiel de FRA40, AUS200 et XAGUSD hors blocs déjà présents.

## Calculs terminés / interrompus / jamais lancés
- Terminés : AUCUN calcul de performance. Ni porte qualité (≥15 ans,
  minimum 8 marchés), ni étape A (segment recherche), ni étapes B/C.
- Le script d'étape A (`panel_c1_stageA.py`, conservé dans ce dossier)
  a été **écrit mais jamais exécuté** : ses fichiers de sortie
  (`panel_c1_gate.json`, `panel_c1_stageA.json`) n'existent pas.
- Interrompus : les 8 jobs CI de collecte restants (annulés avec le run).
- Jamais lancés : étapes B (validation) et C (verrou), détail FDR,
  PANEL-C2, tout code de trading.

## Résultats déjà produits
Aucun résultat de performance n'existe. Aucun chiffre de rendement,
de Sharpe ou de p-value n'a été calculé ni lu pour MOM_TSMOM252 ou
REV_RSI2_TEND sur ce panel. Les tests de multiplicité **128 et 129
n'ont PAS été consommés** (aucune inscription de consommation au
registre ; le compteur n'a pas été incrémenté pour PANEL-C1).

## Commits et registres concernés (tous conservés, rien supprimé)
- Préenregistrement : registre seq **758** (SPEC, sha `7a62cd38…`),
  seq **759** (amendement, sha `f6cafc33…`), seq **760** (rapport
  qualité, aucun signal). Historique et hashes intacts.
- Exécution 2026-12-06 : `519edefc` (sonde), `2e976ea0`/`6861a663`
  (déclencheurs), `26574432` (collecte v1), `d8fee6c4` (collecte v2),
  puis les commits CI de collecte par bloc jusqu'à `25b1b366`.
- Le présent arrêt est inscrit au registre (entrée suivant la seq 799)
  et commité avec ce rapport.

## État du préenregistrement
Inchangé et toujours valide formellement : hypothèse MOM_TSMOM252,
seuil C hiérarchique (alpha 0,05/128), étapes A→B→C, panel de 10
candidats, coûts prudents, amendement 1 (pondération inverse-vol 60 j,
scénarios de swap déclarés). Le gel est une décision de méthodologie,
pas une invalidation du protocole ni de l'hypothèse.

## Conséquences méthodologiques de l'interruption
1. Les données collectées (32 blocs D1 Dukascopy) sont des données
   BRUTES non lues par un signal : elles restent utilisables par une
   future phase, mais tout futur usage devra déclarer qu'elles ont
   été collectées avant le gel et si la porte qualité les concerne.
2. Aucun biais de lecture n'a été introduit : aucun segment
   (recherche/validation/verrou) n'a été ouvert ; le verrou du module
   `vault` n'a jamais été touché pour PANEL-C1.
3. Si une reprise était un jour ordonnée, elle exigerait une décision
   explicite du fondateur, la complétion documentée des 8 blocs
   manquants (ou une porte qualité évaluée sur les données présentes
   selon la règle figée), puis la consommation formelle des tests
   128/129 AVANT le premier calcul — comme le protocole l'exige.
4. PANEL-C2 ne doit pas commencer. Aucun code de trading ne doit être
   dérivé de PANEL-C1 dans cet état.

## Confirmation d'arrêt
- CI GitHub Actions : run `47682350795` = `cancelled` ; aucun run
  PANEL-C1 en file ou en cours au moment de ce rapport.
- Environnement local : aucun processus PANEL-C1 actif.
- Aucune étape supplémentaire ne sera lancée sans nouvelle instruction.
