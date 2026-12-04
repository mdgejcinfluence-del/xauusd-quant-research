# ÉTAPE 0 — INVENTAIRE DES MARCHÉS DISPONIBLES (avant tout test)

| Marché | Symbole | Période | Résolution | Mois manquants | Statut |
|---|---|---|---|---|---|
| Nasdaq-100 | USATECHIDXUSD | 2012-01-19 → 2026-08-31 | D1 (depuis 1min) | aucun dans la plage (~15 % de jours épars perdus au throttling, non interpolés) | **UTILISABLE** |
| S&P 500 | USA500IDXUSD | 2012-01-19 → 2026-08-31 | D1 (depuis 1min) | aucun dans la plage (idem jours épars) | **UTILISABLE** |
| DAX | DEUIDXEUR | 2013-09-30 → 2026-08-28 | D1 (depuis 1min) | absent à la source avant 2013-10 | **UTILISABLE** (à partir de 2013-10) |
| Dollar/yen | USDJPY | 2022-01 → 2026-08 | M1 bid/ask → D1 mid | **aucun trou (56/56 mois)** | **UTILISABLE** |
| Or | XAUUSD | 2021-01 → 2026-05 épars | M1 | 31 mois manquants dans la plage | **EXCLU (trous)** |
| Euro/dollar | EURUSD | 2021-01 → 2026-08 épars | M1 | 16 mois manquants dans la plage | **EXCLU (trous)** |
| Pétrole | — | — | — | aucune donnée jamais collectée | **INDISPONIBLE** |

**Marchés utilisables : 4** — indices : 3 (USTECH, US500, DAX) ;
devises : 1 (USDJPY) ; or : 0 ; pétrole : 0.
Aucun marché ne sera retiré après coup ; XAUUSD et EURUSD sont
exclus AVANT test pour trous documentés ci-dessus, pas pour leurs
résultats (jamais calculés dans cette campagne).
