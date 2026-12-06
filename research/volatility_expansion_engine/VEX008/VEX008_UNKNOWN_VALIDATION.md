# VALIDATION UNKNOWN (point de contrôle A)
Portés : score indisponible → pas de détection ; fenêtre de qualité
dégradée → incertitude ; récupération uniquement via NORMAL après
recovery_bars barres saines ; barre à rendement nul ≠ donnée
manquante (RV nulle mesurée, test Python conservé) ; absence de
barre ≠ rendement nul (GAP coupe les fenêtres, warmup au retour).
NON exécuté faute de MT5 dans l'environnement : le comportement
sur flux réel (barres continues broker, interruptions de connexion,
 Bid/Ask du terminal) — à valider en forward de mesure (phase
suivante du plan), avec le taux d'UNKNOWN comme métrique suivie.
Les protections n'ont été ni supprimées ni relâchées.
