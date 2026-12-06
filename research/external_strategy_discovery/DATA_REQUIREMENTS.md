# DONNEES REQUISES (ce qui manque, par mecanisme)
| Mecanisme | Donnees requises | Ce qu on a | Comment l obtenir (pistes) |
|---|---|---|---|
| Funding crypto (EXT-008) | Historique des funding rates par bourse (toutes 8h, plusieurs annees), frais maker/taker reels, prix perp/spot synchronises | Rien | API publiques des bourses (historiques telechargeables), datasets Kaggle/GitHub de funding; verifier provenance et trous |
| Imbalance / microstructure (EXT-010, EXT-005) | Transactions signees (agresseur), carnet L2 avec files d attente | Ticks de prix seulement (sens non fiable) | Datasets Databento (payant), Kaggle order book (a auditer), flux broker; NE PAS reconstruire depuis les prix |
| Meta-labeling futures (EXT-011) | Barres de volume + couts reels du future MNQ | Rien sur MNQ | Databento/CME; ou transposer la METHODE (pas les resultats) sur des donnees deja acquises legalement |
| Market making (EXT-012) | Carnet complet + acces API de cotation | Rien | Hors perimetre (comptes reels interdits a ce stade) |
| Kaggle (transverse) | Notebooks/datasets documentes | **Acces Kaggle confirme BLOQUE depuis l environnement (HTTP 000, comme Dukascopy direct)** | Passer par CI GitHub Actions (methode du projet) ou telechargement utilisateur; auditer provenance/biais de chaque dataset |
