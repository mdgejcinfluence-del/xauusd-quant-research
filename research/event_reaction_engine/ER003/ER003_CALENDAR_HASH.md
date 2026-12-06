# ER003_CALENDAR_HASH — gel du calendrier (Phase 1)
- Fichier : ER003_FROZEN_EVENT_CALENDAR.csv — 68 événements (34 NFP + 34 CPI), dates de publication extraites des pages d'archives officielles BLS (bls.gov/bls/news-release/empsit.htm et cpi.htm, consultées pendant ER-003 ; l'URL d'archive de chaque communiqué encode sa date de publication, recoupée avec les pages de calendrier annuel bls.gov/schedule/<année>/home.htm pour 2021, 2023, 2024).
- SHA-256 : a80c5ed30df1283c51a8da50a38489b49898e142dfd6ebe7e2e8422493cbe940
- Règles de conversion : 08:30 ET → 12:30 UTC (EDT, 2e dimanche de mars → 1er dimanche de novembre) ou 13:30 UTC (EST). Horloge du corpus = UTC (ER002_TIMEZONE_AUDIT, 3 contrôles indépendants).
- Statut : calendrier commité et hashé AVANT toute utilisation dans l'étude. Aucun événement déplacé pour correspondre à un prix ; tout événement dont la fenêtre tombe sur des données inexploitables sera EXCLU et documenté, jamais re-daté.
- Note d'échantillon : les événements retenus sont ceux dont le MOIS DE PUBLICATION est présent dans le corpus (34 mois non contigus) ; les publications des mois absents sont hors périmètre par construction, pas par choix discrétionnaire.
