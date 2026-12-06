# CORRESPONDANCE DES 14 MODULES PYTHON → MQL5
1 Data Input → boucle OnCalculate (barres clôturées) / lecture CSV du script de parité.
2 Data Quality → flags dans CVexEngine::ProcessBar (OK/GAP/STALE≥3/BAD_SPREAD).
3 Volatility Measurement → VexMeasures.mqh (RV/BV) + Parkinson interne au moteur.
4 Seasonal Adjustment → historique par créneau en liste chaînée (SeasonalProfile), jour courant exclu.
5 Regime Detection → percentile par liste triée à insertion + seuil simple.
6 Jump Classification → VexJumpShare/VexJumpClass.
7 Expansion Qualification → bloc TRANSITION du moteur (score de maintien, sauts, incertitude).
8 Persistence Assessment → suivi d'épisode + amplitudes closes (critères VEX-007 portés).
9 State Machine → VexStateMachine.mqh (énumération, transitions autorisées vérifiées).
10 Directional Analysis → absent (NOT_EVALUATED côté Python ; aucun champ directionnel émis).
11 Execution Conditions → statut d'exécution dans l'événement (spread manquant = BLOCKED ; slippage déclaré).
12 Uncertainty Management → 4 composantes portées (u1 qualité, u2 désaccord Parkinson, u3 complétude, u4 vol-of-vol — y compris la bizarrerie du référentiel : u4 calculé sur les plus grands scores triés, reproduite et documentée plutôt que « corrigée » unilatéralement).
13 Signal Output → VexEvent + buffer d'indicateur + Print horodaté.
14 Diagnostics & Logging → log_lines en mémoire + Print ; persistance fichier à charge de l'hôte MT5.
