# ÉTAT DES 14 MODULES
1 Data Input IMPLÉMENTÉ (déduplication, rejet désordre, diagnostics).
2 Data Quality IMPLÉMENTÉ (OK/GAP/STALE/BAD_SPREAD ; coupe des fenêtres).
3 Volatility Measurement IMPLÉMENTÉ (RV/BV/Parkinson contrôle).
4 Seasonal Adjustment IMPLÉMENTÉ (walk-forward, anti-fuite testée).
5 Regime Detection IMPLÉMENTÉ (seuil simple principal ; percentiles).
6 Jump Classification IMPLÉMENTÉ (GRADUAL/JUMP_DOMINANT/UNKNOWN_JUMP).
7 Expansion Qualification IMPLÉMENTÉ (score de maintien + sauts + incertitude).
8 Persistence Assessment IMPLÉMENTÉ PARTIELLEMENT : âge et amplitude
   réalisée suivis ; le percentile d'amplitude historique reste null
   en v1 (historique d'épisodes à accumuler en usage réel — déclaré
   dans le schéma comme nullable, pas inventé).
9 State Machine IMPLÉMENTÉ (7 états, transitions interdites testées).
10 Directional Analysis INTERFACE SEULE (NOT_EVALUATED, désactivé).
11 Execution Conditions IMPLÉMENTÉ (spread/quantile/créneau configuré/
    fraîcheur ; SLIPPAGE_NOT_MODELLED toujours déclaré).
12 Uncertainty Management IMPLÉMENTÉ (4 composantes VEX-005).
13 Signal Output IMPLÉMENTÉ (schéma VEX-005, champs vérifiés par test).
14 Diagnostics & Logging IMPLÉMENTÉ (records EVENT/DETECTION/
    STATE_CHANGE/UNKNOWN en JSON Lines déterministe).
