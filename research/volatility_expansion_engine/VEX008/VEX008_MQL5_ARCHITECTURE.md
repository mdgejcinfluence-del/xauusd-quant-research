# ARCHITECTURE MQL5
Choix : INDICATEUR (VEX_Measure.mq5) plutôt qu'EA — un indicateur ne
peut matériellement pas passer d'ordres, ce qui rend l'absence de
capacité de trading structurelle et pas seulement conventionnelle ;
OnCalculate traite uniquement les barres CLÔTURÉES (la barre en
formation est exclue), alimentation incrémentale (processed_up_to,
pas de recalcul complet à chaque tick). Fichiers : VexConfig.mqh,
VexMeasures.mqh, VexStateMachine.mqh, VexEngine.mqh (chaîne complète),
VEX_Measure.mq5, VexParityTest.mq5 (script de parité par fichiers).
Dans MT5, bid = close du graphique, ask reconstruit par le spread
de la barre (buffer spread d'OnCalculate) : convention déclarée,
car l'historique tick bid/ask n'existe pas dans un graphique.
