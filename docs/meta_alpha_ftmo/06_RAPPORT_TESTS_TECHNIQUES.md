# Rapport des tests techniques
Tests miroirs Python (meta_alpha_anomaly_system/tests/run_ea_tests.py): 17 PASS / 0 FAIL — table de risque 0,25 % (2 500 a 100 000), base prudente min(capital, equity) sans augmentation par les profits, volume au pas avec refus si le minimum impose un risque excessif, conversion CE(S)T (hiver/ete/bascule de mars et d'octobre a 01:00 UTC), seuil journalier FTMO 2-Step (balance minuit - 5 %).
Tests du depot re-executes ce cycle: voir le rapport de regression complet dans le commit (suites ADS/V2/V3/V3.1/EA).
Non testes (impossibles sans MT5/Windows): compilation reelle, execution en terminal, WebRequest reel vers Gemini, comportement sur compte demo. Ces elements sont NOT_VALIDATED.
Aucun backtest historique n'a ete execute (decision du fondateur, Partie 17 du mandat): les seuils de strategie sont des parametres de conception non valides statistiquement.
