# BUDGET — scénarios chiffrés (sources dans FUTURES_DATA_PROVIDER_INVENTORY.csv, consultées le 2026-12-06)
| Besoin | Option la moins chère suffisante | Budget de départ | Limite |
|---|---|---|---|
| Volume Profile sérieux (trades NQ, 2-3 ans) | Databento usage-based, schéma trades (+ OHLCV inclus ou peu cher) | Crédit gratuit 125 $ pour tester le coût réel au Go, puis budget selon devis du portail (ne pas extrapoler le « dès 0,50 $/GB » : le taux dépend du schéma) | Coût exact seulement visible dans le portail après inscription gratuite |
| Order flow / imbalance (trades signés) | Même option (les trades Databento portent le sens agresseur) | Idem | Horodatage nanoseconde, format DBN à convertir |
| Carnet / MBO | Databento Standard 199 $/mois (1 mois de L3 inclus) pour un essai | 199 $ − 125 $ de crédit = ~74 $ le premier mois | Au-delà d'un mois d'historique MBO, coût au Go élevé ou plans à 1 750 $/mois |
| Temps réel seul (pas l'historique long) | IQFeed Core 108,15 $ + US Futures 24,87 $ + frais CME (~78,58 $ non-pro) ≈ 212 $/mois + 50 $ de démarrage | ~262 $ le premier mois | Tick limité à 180 jours : ne sert pas un backtest pluriannuel |
Aucun achat n'est fait ni pré-autorisé par ce document.
