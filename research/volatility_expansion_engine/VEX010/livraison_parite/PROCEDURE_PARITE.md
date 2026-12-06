# VEX — TEST COURT DE PARITÉ MT5 (1 728 barres, quelques secondes)
Objectif : faire tourner le VRAI code MQL5 sur 1 728 barres connues et
récupérer un fichier que je comparerai ligne par ligne au référentiel Python.
Aucun ordre, aucun backtest long : un script, une exécution, un fichier.

## Contenu du paquet
- VexParityTest.mq5 + VexEngine.mqh, VexConfig.mqh, VexMeasures.mqh, VexStateMachine.mqh
- vex_vectors_input.csv : les 1 728 barres d'entrée (NE PAS modifier).
- VEX_Measure.mq5 : l'indicateur corrigé [REPLAY]/[LIVE] (à recompiler aussi, voir plus bas).

## Étapes (5 minutes)
1. Dans MT5 : Fichier → Ouvrir le dossier des données.
2. Copiez **vex_vectors_input.csv** dans **MQL5\Files\**.
3. Copiez **VexParityTest.mq5** et les 4 fichiers .mqh dans **MQL5\Scripts\**
   (les .mqh doivent être dans le même dossier que le script).
4. Dans MetaEditor, ouvrez Scripts\VexParityTest.mq5 et compilez (F7).
   Attendu : 0 errors. (En cas d'erreurs : copiez-moi le texte exact.)
5. Dans MT5, glissez le script **VexParityTest** sur n'importe quel graphique
   (le graphique ne sert qu'à lancer le script ; rien ne s'y affiche).
   Le script lit les 1 728 barres, les traite, et écrit le résultat.
   Dans l'onglet Experts/Journal, le message final doit être :
   « VEX parity: termine, sortie ecrite: vex_vectors_output.csv ».
6. Récupérez le fichier produit : **MQL5\Files\vex_vectors_output.csv**
   (une ligne par barre : timestamp ; état ; EVENT éventuel).
7. Transmettez-moi ce fichier **vex_vectors_output.csv** tel quel.

## Optionnel mais utile (30 secondes)
Recompilez aussi le nouvel **VEX_Measure.mq5** (dans MQL5\Indicators\VEX\)
pour bénéficier des étiquettes [REPLAY]/[LIVE] lors de vos prochaines
observations. Non requis pour le test de parité.

## Ce que je ferai du fichier
Comparaison automatique aux états attendus du référentiel Python
(1 728 lignes) : première divergence localisée à la barre près,
rapport de parité, et correction si le code MQL5 diverge.
Ne renommez pas, n'ouvrez pas dans Excel (risque de réenregistrement
avec un autre séparateur) : transmettez le fichier brut.
