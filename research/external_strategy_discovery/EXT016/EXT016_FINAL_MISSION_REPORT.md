# RAPPORT FINAL DE MISSION EXT-016 (Round 2 + Futures Data)
Réponses aux 12 questions imposées :
1. Dépôts GitHub trouvés : 23 entrées d'inventaire (Rounds 1+2).
2. Inspectés intégralement (code lu) : 10 au total (5 par round environ).
3. Clonés : 9-10 (lecture seule, hors dépôt, aucun exécuté).
4. Audités ligne par ligne : les mêmes (audits dans EXT016_SOURCE_CODE_AUDITS.md et Round 1).
5. Stratégies réellement nouvelles : **0** ; mécanismes/mesures nouveaux : VPIN (régime), Volume Profile (données bloquées), CVD (brique).
6. Reproduites : **0** (aucun résultat annoncé rejouable avec les données accessibles).
7. Rejetées/doublons : familles EMA/RSI/MACD, ORB et variantes, paires, grids, ICT générique, order flow crypto hors périmètre.
8. Bloquées par les données : EXT-013/014, EXT-017, EXT-020 (et EXT-005/010/012 du Round 1).
9. Candidate A : **NON, A reste vide.**
10. Données futures accessibles : gratuitement, NQ 5 min Yahoo ~60 j (déjà utilisé) ; sérieusement, Databento usage-based (trades depuis 2010, MBO depuis 2017), IQFeed (tick 180 j), CME DataMine (licence).
11. Meilleur compromis : Databento usage-based + crédit gratuit 125 $ pour mesurer le coût réel d'un mois de trades NQ (voir FUTURES_DATA_RECOMMENDATION.md).
12. Prochaine expérience justifiée : décider (fondateur) l'essai Databento à crédit gratuit ; préenregistrer ensuite une étude de données/mécanisme (VPIN ou Volume Profile sur trades réels) AVANT tout backtest ; sinon, clore la famille order flow/volume côté CFD.
Branche : branche de session Arena (branche dédiée impossible,
session verrouillée ; main intacte). Tests exécutés : aucun backtest,
aucun code externe exécuté. Livrables : ce dossier EXT016/ (9 fichiers
Axe A, 5 fichiers Axe B, présent rapport).
