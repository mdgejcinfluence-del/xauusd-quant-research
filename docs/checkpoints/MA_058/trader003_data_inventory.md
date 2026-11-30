# Inventaire TRADER_003 (etape 0)
Source primaire: DetailedStatement.htm (hors depot, SHA-256
consigne en MA-040), 374 positions XAUUSDc du 2026-09-30 au
2026-11-27, 172 buy / 202 sell, profit total +7 323,59 (unites
du statement), SL/TP nuls partout, commissions et swaps nuls,
identite PnL verifiee 374/374 en MA-040. Source de travail:
docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv
(ticket, o_id, code flux T, temps, sens, taille, prix, profit).
IMPORTANT (rappel du mandat): ce compte est le SUIVEUR d'une
copie proportionnelle (lot/1 000 USC median 0,0111, MA-040) —
les volumes sont ceux du copieur, pas le sizing du compte
maitre; les flux T concurrents (T3 281 positions, T1, T4, T6)
restent non identifies semantiquement. Paniers: les 188 de
MA-043 (basket_reconstruction.csv). Rien n'est presente comme
l'historique du maitre.