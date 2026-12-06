# AUDIT QUALITÉ DES DONNÉES (mesuré ce jour, avant l'étude)
- Fichiers présents : 34 mensuels XAUUSD (liste et empreintes
  sha256 tronquées dans VEX_EVENT_STUDY_DATA_MANIFEST) ; 1196640 lignes M1.
- Champs : ts, bid_o/h/l/c, ask_o/h/l/c (vérifiés sur fichiers).
- Doublons d'horodatage : 0 sur les fichiers audités ; spreads
  négatifs : 0 ; spread médian ≈ 2,0-2,5 bp, p95 ≈ 7-13 bp selon le mois.
- Trous : intra-mois rares (> 5 min : 0 à 4 par mois, fermetures) ;
  INTER-MOIS importants : 2021-06→12, 2022-04→12, 2024-04→12 et
  autres mois absents — l'étude ne traverse jamais un trou > 10 min.
- Fuseau horaire des timestamps : NON documenté dans le dépôt →
  traité comme « heure enregistrée » ; les analyses par créneau
  sont donc relatives à cette horloge, pas affirmées en UTC.
- Corpus ticks 685 M : toujours non ré-inventorié dans cet
  environnement (packs non ouverts) — aucune affirmation dessus.
- Limites : barres M1 (pas de ticks) → BV approchée sur M5 ;
  pas de calendrier d'annonces ; slippage non observable.
