# DONNÉES REQUISES (et état réel du corpus)
À vérifier avant usage (ne pas supposer) : le corpus XAUUSD annoncé
(685 118 625 ticks, 348 partitions, 2010-01-04 → 2026-09-30, trou
documenté 2026-10-01 → 2026-11-26) doit être ré-inventorié au moment
de l'étude (comptages par partition, doublons, trous, bid/ask
présents ou non, qualité des horodatages). Le corpus historique
n'est pas automatiquement représentatif des cotations FTMO MT5.
Par instrument (XAUUSD, EURUSD, Nasdaq CFD) : bid ET ask (sinon les
classes F3/F10 sont inopérantes), alignement de session et DST
explicites, spécifications du symbole FTMO (digits, tick value,
spread typique) relevées sur MT5 le jour du forward.
Chaque marché analysé séparément ; aucun modèle combiné avant des
résultats par marché.
