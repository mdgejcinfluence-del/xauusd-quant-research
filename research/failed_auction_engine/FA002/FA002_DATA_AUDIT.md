# FA002_DATA_AUDIT — audit descriptif (AVANT tout calcul d'événement)
Source : `scripts/fa002_data_audit.py`, sortie `results/data_audit.json`.
Aucune détection d'événement, aucune performance dans ce document.
- Fichiers : 34 fichiers mensuels `BARS_XAUUSD_*.csv.gz`, **1 196 640 lignes M1**
  bid ET ask (colonnes bid_o/h/l/c, ask_o/h/l/c), identique au corpus VEX-004.
- Mois présents : 2021-01→05, 2022-01→03, 2023-01→12, 2024-01→04,
  2025-01→05, 2026-01→05. **Non contigus** : trous inter-mois assumés,
  aucun calcul ne traverse un trou > 10 minutes (règle héritée VEX-004).
- Fuseau horaire des timestamps : **NON confirmé** (heure enregistrée,
  jamais convertie silencieusement). Toute interprétation « session »
  est donc exprimée en heure enregistrée et étiquetée comme telle.
- Barres M1 figées (o=h=l=c) : **24 % à 43 % selon le mois** (artefact du
  corpus discontinu déjà documenté en VEX-006/009 : barres reportées sur
  les périodes sans cotation). Conséquence figée au protocole : les
  extrêmes de jour de référence exigent un jour « valide » (voir
  préenregistrement) et les sessions sont reconstruites par jour civil
  d'heure enregistrée, sans prétendre à une session d'échange réelle.
- Spread M1 (ask_c−bid_c, en bp du prix) : médiane mensuelle **1,5 à 2,5 bp**,
  p90 mensuel 3,2 à 10,3 bp ; aucun spread nul ou négatif observé.
- Tick volume : **absent des fichiers barres** (aucune colonne volume).
  Conformément à FA-001, aucun POC volume n'est utilisé ; FA-002 n'utilise
  d'ailleurs aucun POC (définitions prix/temps uniquement). Le tick volume
  CFD, de toute façon, ne serait pas un volume global (FA-001).
- Reconstruction de sessions : possible en heure enregistrée par jour
  civil ; l'Initial Balance FA-B est définie sur 07:00–07:59 heure
  enregistrée (proxy d'ouverture européenne, étiqueté proxy, fuseau non
  confirmé — limitation déclarée, pas un fait de marché).
- Jours par mois : 17 à 30 jours avec données (inventaires par fichier
  dans `results/data_audit.json`).
Verdict d'audit : données **suffisantes pour les définitions FA-A et FA-B**
(prix bid/ask M1 → M5), insuffisantes pour tout POC volume et pour toute
analyse d'annonces horodatées fiables (aucun calendrier dans le dépôt).
