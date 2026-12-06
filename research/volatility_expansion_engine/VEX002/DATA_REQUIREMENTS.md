# BESOINS EN DONNÉES (écart entre requis et disponible)
| Besoin | Pour quoi | Disponible (vérifié) | Manquant |
|---|---|---|---|
| Barres 1 min bid+ask XAUUSD multi-années | RV, spread par état, saisonnalité | Oui, dépôt : 2021-2026 (fichiers mensuels bid/ask) ; corpus ticks 2010-2026 rapporté mais non ré-inventorié ici | Avant 2021 en barres bid/ask dans le dépôt |
| Ticks bid/ask horodatés fins | BV propre, choix de fréquence | Corpus externe certifié (non ouvert) | Ré-inventaire au moment de l'étude |
| Calendrier des annonces | Classe F4 sans deviner | Non | Calendrier historique (ou journalisation des heures connues 8h30 ET comme proxy déclaré) |
| Spécifications FTMO MT5 du symbole | Coûts et exécution réels | Non (jamais relevées) | Relevé sur MT5 démo (digits, tick value, spread live, swap) |
| Volume réel / sens agresseur | Order flow | Non (tick volume = PARTIEL) | Source futures (Axe B EXT-016 : Databento) — hors VEX cœur |
| EURUSD / Nasdaq CFD équivalents | Réplication inter-marchés | EURUSD bid/ask présent ; USTECH M1 présent | Nasdaq bid/ask séparés selon usage |
Règle : l'étude démarre sur ce qui est vérifié dans le dépôt ; tout
besoin non couvert est déclaré dans le préenregistrement, pas comblé
par une approximation silencieuse.
