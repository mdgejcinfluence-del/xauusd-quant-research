# META001_CORPUS_INVENTORY — inventaire du corpus XAUUSD audité
Périmètre : les 34 fichiers mensuels BARS_XAUUSD_*.csv.gz de docs/checkpoints/PROGRAMME_EDGE/bars/ (2021-01 → 2026-05, mois non contigus), soit 1,196,640 barres M1 bid/ask. C'est le corpus ayant alimenté FA-001→FA-004, IC-001/IC-002 (barres M5 reconstruites depuis ces M1, 239 328 barres M5 documentées par IC-002) et ER-001→ER-003 ; VEX-001→VEX-012 a opéré sur la même chaîne d'export de barres du programme (voir VEX_IMPACT pour la réserve d'attribution exacte). Aucun fichier source n'a été modifié ni complété.
Vue annuelle (jours présents dans les fichiers / jours ouvrés manquants à l'intérieur des mois présents / barres figées) :
- 2021 : 128 jours présents, 18 jours ouvrés absents, figées 35.3 %, 184,320 barres
- 2022 : 71 jours présents, 11 jours ouvrés absents, figées 29.0 %, 102,240 barres
- 2023 : 287 jours présents, 58 jours ouvrés absents, figées 34.0 %, 413,280 barres
- 2024 : 89 jours présents, 24 jours ouvrés absents, figées 33.5 %, 128,160 barres
- 2025 : 129 jours présents, 15 jours ouvrés absents, figées 32.5 %, 185,760 barres
- 2026 : 127 jours présents, 17 jours ouvrés absents, figées 33.7 %, 182,880 barres
Détail mensuel complet : META001_CALENDAR_COVERAGE.csv. Constat d'ensemble : aucun des 34 mois n'est complet en jours ouvrés ; les mois « présents » couvrent 17 à 30 jours calendaires. Le corpus est un échantillon de journées, pas un historique continu — fait désormais mesuré au lieu d'être supposé.
