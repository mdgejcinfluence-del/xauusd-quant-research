# edge_finder — PHASE 1 : ARCHITECTURE (aucun test de marché)
Outil réutilisable de recherche d'edges. Il RÉUTILISE : le registre
du projet (séquence 753, compteur hérité = **127 tests consommés**),
la discipline de préenregistrement, et le segment scellé EDGE
(2025-09-26→2026-08-31, usage unique). Aucune règle existante
n'est modifiée ; l'outil ne contient aucune stratégie nouvelle.

## Pipeline (ci_tools/edge_finder/, 6 modules + orchestrateur)
1. **data.py** — chargement, contrôle de trous (jours ouvrés
   manquants en D1 / gros écarts en intraday, fériés à expliquer),
   conversion de fuseau (séance America/New_York par défaut),
   **découpe par temps figée 60 % recherche / 20 % validation /
   20 % verrou** (le verrou n'est jamais retourné, seules ses
   bornes), registre des données déjà lues (`data_registry.json`,
   initialisé avec l'inventaire de la Phase 1 du bilan : XAUUSD,
   USTECH, US500/DAX D1, USDJPY = LUS ; segment EDGE = SCELLÉ).
2. **signals.py** — bibliothèque **FERMÉE** de 7 signaux écrits
   d'avance, chacun avec raison économique et paramètres standards
   publiés : TEND_MA200 (Faber), MOM_TSMOM252 (Moskowitz et al.),
   REV_RSI2_TEND (Connors), REV_Z20, SAIS_NUIT (overnight),
   VOL_BREAKOUT20 (Donchian), CARRY_ROLL (inactif sans données de
   carry). Ajout interdit après résultats : tout ajout exigera un
   amendement au registre avant usage.
3. **evaluator.py** — rendements de positions exécutées à la barre
   suivante (anti-fuite par construction), coûts en bp testés à
   **1×, 2×, 3×** (réels export MT5 quand disponibles, sinon
   prudents déclarés), **filtre 2× : l'effet brut doit dépasser
   2× le coût moyen, sinon rejet automatique**.
4. **multiplicity.py** — compteur global persistant initialisé à
   127, consommé **AVANT** chaque évaluation ; Bonferroni sur le
   total ; Benjamini-Hochberg (FDR) ; **Deflated Sharpe** (Bailey &
   López de Prado) ; **test de réalité de White** (bootstrap par
   blocs sur le meilleur signal) ; hasard conditionné (flips de
   signes sur les R).
5. **vault.py** — le verrou : `ouvrir_verrou(hypothesis_id, …)`
   délivre un jeton unique journalisé (date, bornes, empreinte) ;
   **toute seconde lecture lève PermissionError**. Le segment EDGE
   y est déclaré scellé, une seule hypothèse, EURUSD seul propre.
6. **report.py** — tableau unique automatique (signal, marché, n,
   effet brut, Sharpes à 1×/2×/3×, p, DSR, filtre 2×, verdict) +
   **effet minimal détectable** pour la quantité de données
   disponible + nombre de tests consommés. Verdicts : SURVIT /
   REJETÉ / INSUFFISANT (puissance) — SURVIT ne vaut jamais
   validation (forward démo après verrou).
`pipeline.explorer()` enchaîne 1→4 dans l'ordre imposé sur les
segments recherche/validation uniquement ; le verrou passe par le
module 5, jamais par l'explorateur.

## Ce que l'outil ne fait pas (par construction)
Pas de génération aveugle de signaux ; pas d'optimisation de
paramètres (les paramètres sont ceux de la bibliothèque) ; pas de
lecture du verrou sans jeton nommé ; pas de verdict sans compteur
consommé ; pas de coût inventé (réel MT5 ou prudent déclaré).

## État à la fin de la Phase 1
Code écrit et compilé, registres initialisés (compteur 127,
inventaire des données lues, segment scellé déclaré). **Aucun
test de marché n'a été exécuté.** La Phase 2 (auto-validation :
puissance sur edge synthétique connu, faux positifs sur données
mélangées ≤5 %, test de fuite, rejeu des verdicts connus dont
MA200) est obligatoire avant tout usage.
