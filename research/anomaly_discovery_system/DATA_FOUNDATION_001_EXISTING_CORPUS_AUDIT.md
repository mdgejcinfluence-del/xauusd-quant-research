# DATA_FOUNDATION_001 — Audit du corpus XAUUSD existant (ADS-001)
Date: 2026-12-07. Portée: inventaire réel, lecture des métadonnées, aucun calcul d'anomalie ici.

## Corpus A — Barres M1 Bid/Ask, docs/checkpoints/PROGRAMME_EDGE/bars/ (corpus principal historique)
34 fichiers CSV.gz mensuels, 2021-01 à 2026-05 (non contigus), 1 196 640 barres, 57 Mo, UTC, Bid/Ask présents.
Audit déjà effectué et gelé par META-001 (incorporé par référence, non réécrit): 143 journées ouvrées absentes, aucun mois complet,
33,46 % de barres figées (O=H=L=C), 54,2 % sur 21-24 UTC, spread médian 1,94 bp. Chargeur, gel et provenance: export HFM présumé, origine exacte et type de compte NON établis (STR-002/M1).
Classification: ACCEPTED_WITH_LIMITATIONS pour la découverte M1 Bid/Ask 2021-2026 (fenêtres CLEAN par journée seulement; exclure fenêtres franchissant un jour absent).

## Corpus B — Fichier long M1 prix uniques, racine du dépôt (XAUUSD_part_01..07.parquet.part)
7 fragments d'un seul flux Parquet (PAR1 en tête du fragment 1, pied dans le fragment 7): aucun fragment n'est un Parquet autonome.
Flux joint vérifié physiquement pendant ADS-001: 5 874 003 barres M1, 2010-01-01 00:02 UTC au 2026-08-30 23:58 UTC, schéma timestamp UTC + OHLC + volume (fractionnaire, ~0,002-0,01: ni volume tick ni lots plausibles — nature non établie), 0 doublon, 0 prix invalide, 0,388 % de barres figées, trous >1 h: 3 695 (week-ends/fériés inclus; détail non décomposé en flux). Couverture annuelle ~340-365 k barres/an, toutes années 2010-2026 présentes.
Provenance: NON établie dans le dépôt (KAGGLE_ETAT.txt montre des datasets Kaggle du compte shalom5123, uploadés 2026-11; lien exact avec ce fichier non documenté). Prix uniques: aucun Bid/Ask, aucun spread, aucune qualification économique possible.
Classification: PARTIALLY_USABLE — découverte statistique exploratoire de mécanismes temporels/volatilité uniquement; PROVENANCE_UNKNOWN tant que la source exacte n'est pas documentée; INTERDIT pour toute conclusion d'exécution.

## Corpus C — Dukascopy prospectif, research/MA-EDGE-02/data/
Parquets journaliers 2026-10 et 2026-11 (voir COLLECT_MANIFEST.json), Bid/Ask horodatés ms, source Dukascopy identifiée.
Qualité antérieurement vérifiée (0 violation Bid<Ask sur le pilote). Classification: ACCEPTED pour observation prospective et étude de spreads FOURNISSEUR (jamais FTMO), période courte.

## Corpus D — Ticks partiels
research/HFM-NATIVE-DATA/external_reference/raw/HISTDATA_T_XAUUSD_201001.zip (ticks HistData, un mois échantillon), STOOQ_XAUUSD_DAILY.csv (quotidien Stooq).
PARTIALLY_USABLE (échantillons de méthode), couverture insuffisante pour la découverte.

## Héritage et limites
META-001 n'est pas "résolu": ses limites (jours absents, figées, origine) s'appliquent au corpus A. Aucun corpus ne donne les coûts FTMO. Décision Cas: B (données exploitables avec limitations majeures) + C (Bid/Ask long insuffisant: le seul Bid/Ask long est le corpus A, 2021-2026 troue).
