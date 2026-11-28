# Inventaire des donnees exploitees
| Source | Emplacement | Couverture | Qualite | Usage |
| Releve certifie | docs/checkpoints/TRADER_003/trades_certified.csv | 2026-09-30 a 11-27, 374 trades | SHA + reconciliation exacte | comportement, paniers |
| Episodes reconstruits | TRADER_BEHAVIORAL_DOSSIER.json | 172 episodes | chevauchement temporel | etats, geometrie |
| Ticks alignes | research/MA-EDGE-02/data/duka_2026-11-2*.parquet | 20-27 nov 2026 (jours partiels) | appariement 0,79bp UTC+2 | declencheur |
| Corpus historique | Kaggle verifie 2010-2019 + Drive 348 (seq525) | jusqu au 2026-09-30 | SHA manifeste | simulations hors echantillon |
| Registres d experiences | checkpoints 010-016 + chaine seq1-565 | complet | chaine verifiee | anti-repetition |
| Positions ouvertes / marge | ABSENTES | — | — | limite documentee |
Exploitation: toutes les sources ci-dessus ont ete consommees par au
moins une mission; les fichiers du depot non lies a TRADER_003
(ancien trader, Colorful, ME-001 protege) sont hors perimetre par
gouvernance, pas par negligence.