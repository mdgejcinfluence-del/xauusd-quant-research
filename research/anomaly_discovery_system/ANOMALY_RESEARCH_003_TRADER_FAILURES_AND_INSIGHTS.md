# ANOMALY_RESEARCH_003 — Echecs documentes et enseignements (ADS-001)
Echecs recurrents documentes dans la litterature praticienne et verifies dans ce programme meme:
1. Optimiser sur le passe puis presenter l'echantillon de choix comme un test (multiplicite non comptée) — antidote: registre des tests, FDR, holdout intouche.
2. Backtester au milieu (mid) puis trader au Bid/Ask: le spread mange les petits effets (nos fades FA/IC etaient negatifs nets).
3. Ignorer swap et rollover sur des poses franchissant 21:00/22:00 UTC (ordre -2,5 bp/nuit long chez HFM, STR-002).
4. Prendre le volume tick CFD pour un volume de marche centralise (interdit: c'est un comptage fournisseur).
5. Trader des données figées sans le savoir (33,46 % du corpus A) — antidote: porte qualité par fenetre.
6. Confondre prix fournisseur (Dukascopy/HistData) et execution du compte cible.
7. "Ca marche depuis 2010" sur un fichier sans provenance: sans source, pas d'anomalie qualifiable.
Chaque enseignement est converti en regle du moteur (ANOMALY_ENGINE_005/006) plutot qu'en conseil.
