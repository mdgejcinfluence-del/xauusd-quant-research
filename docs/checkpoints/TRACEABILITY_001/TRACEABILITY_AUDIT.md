# AUDIT DE TRAÇABILITÉ TRADER → MOTEUR (seq547–548)

Classification : PROUVÉ / PARTIELLEMENT PROUVÉ / NON PROUVÉ / ABSENT.
Preuve par le code (appels réels), pas par les noms de modules.

## 1. Chaîne réelle, maillon par maillon
| Maillon | Fichiers / fonctions | Consommation réelle | Statut |
|---|---|---|---|
| Données du trader | `docs/checkpoints/TRADER_CANDIDATE_002/dossier_brut.json` (6 lignes, source HFM) | dossier réel fourni par le fondateur | PROUVÉ |
| Ingestion (A) | `ere/intake.py: qualify_dossier` → `ere/engines.py: engine_a_ingest` | exécutée sur le dossier réel (seq504–507, `intake_report.json`: accepté, fuseau ABSENT signalé) | PROUVÉ |
| Comportement (B) | `engine_b_profile` | exécutée dans la tranche verticale et les tests — sur données **synthétiques** ; sur le dossier réel, le profilage est resté documentaire (rapports) | PARTIELLEMENT PROUVÉ |
| Hypothèses (C) | `engine_c_hypotheses` | familles génériques codées, jamais alimentées par le profil réel du trader de référence | NON PROUVÉ (rupture n°1) |
| Sélection des expériences | `ere/cycle.py: run_cycle`, `ci_tools/next_selection.py` (v1) | `run_cycle` choisit parmi une liste codée en dur ; `next_selection` ne lisait **que** le CSV GO-LIVE-010 | ABSENT pour le trader (rupture n°2) |
| Expériences marché | campagnes GO-LIVE-001→011 | origine réelle : méta-recherche marché (synthèse seq538) et enchaînements d'agent — **aucune ne dérive d'une hypothèse du trader** | PROUVÉ (origine marché, pas trader) |
| Validation I | `engine_ia_validate`, gates | jamais alimentée par un objet issu du trader | PARTIELLEMENT PROUVÉ |
| Boucle retour vers le trader | — | aucun résultat de campagne n'a jamais modifié une hypothèse TA | ABSENT (rupture n°3) |

## 2. Verdict
**La rupture est confirmée** : les moteurs A–C existent et A a réellement
ingéré le dossier, mais la chaîne se brise après B. Les expériences
GO-LIVE-005 à 011 proviennent à 100 % de la recherche indépendante
(synthèse de méta-recherche seq538, décisions d'enchaînement seq541–545) ;
`NEXT.json` v1 pouvait sélectionner indéfiniment des familles générales
sans jamais revenir au trader. La Mission B était devenue l'objectif ;
la Mission A survivait comme documentation.

## 3. Correction appliquée (minimale, sans rien détruire)
- **`ere/traceability.py`** (nouveau) : chaîne construite depuis le dossier
  réel — observations identifiées (OBS-ALLBUY, OBS-BASKET, OBS-DUR,
  OBS-NOPRICE, OBS-BIO, 3 épisodes), hypothèses TA-1/TA-2/TA-3/TA-NULLE
  citant leurs observations sources, chacune avec prédiction divergente
  et expérience liée. Test : `test_traceability_chain_from_real_dossier`.
- **`ci_tools/next_selection.py` v2** : consomme la chaîne ; toute
  expérience dérivée du trader prête et non exécutée est prioritaire
  dans `NEXT.json` (section `tracabilite_mission_A`) ; registre
  `EXECUTED.json` anti-répétition.
- **EXP-TA-1 exécutée** (première expérience réellement dérivée du
  trader) : impulsions haussières 1 min, semaine du 20–27 nov 2026
  incluant le jour d'activité. Continuation Mid +0,58 bp à 1 min, ~0 à
  3 min ; **PnL d'achat exécutable négatif aux deux horizons
  (−0,81/−0,69 bp)** → la forme « continuation après impulsion » de TA-1
  est réfutée comme mécanisme exécutable. Fenêtres d'épisodes : le
  scénario GMT+2 (non retenu, fuseau officiellement UNKNOWN) précède les
  3 épisodes d'impulsions haussières marquées (+32,6/+12,6/+19,9 bp) —
  indice convergent, pas une identification.

## 4. État après correction
Chaîne trader → hypothèses → expérience → verdict : **PROUVÉE sur un
cycle complet (TA-1 → EXP-TA-1 → réfutation exécutable)**. TA-2/TA-3
restent bloquées par la pièce discriminante (fuseau documenté ou export
prix) — la sélection le déclare au lieu de les contourner. La Mission B
continue comme axe complémentaire explicite. Tests : 39/39 PASS.
