# VEX v1 — ÉTAPE A : INSTALLATION ET TEST COURT SUR VOTRE PC (MT5)
Composant : indicateur d'OBSERVATION. Il ne peut pas passer d'ordres
(un indicateur n'a pas accès aux fonctions de trading, et le code
n'en contient aucune). Aucun compte réel requis : un compte DÉMO suffit.

## Fichiers livrés (ce dossier)
- VEX_Measure.mq5      : l'indicateur à compiler et attacher au graphique.
- VexEngine.mqh        : le moteur (inclus automatiquement).
- VexConfig.mqh        : la configuration (défauts du référentiel Python).
- VexMeasures.mqh      : les formules RV/BV.
- VexStateMachine.mqh  : la machine à 7 états.
- VexParityTest.mq5    : script de parité (étape B, NE PAS lancer maintenant).

## Installation (5 minutes)
1. Dans MT5 : Fichier → Ouvrir le dossier des données.
2. Ouvrez le sous-dossier MQL5\Indicators\ et créez-y un dossier VEX.
3. Copiez les 5 fichiers VEX_Measure.mq5 + les 4 .mqh dans MQL5\Indicators\VEX\.
   (VexParityTest.mq5 ira plus tard dans MQL5\Scripts\ — inutile à l'étape A.)
4. Ouvrez MetaEditor (F7 depuis MT5), naviguez jusqu'à
   Indicators\VEX\VEX_Measure.mq5, puis Compile (F7).

## Compilation — critère de réussite
- Résultat attendu : « 0 errors, 0 warnings » (ou avertissements mineurs à me transmettre).
- SI ERREURS : copiez le texte exact des erreurs (onglet Errors) et transmettez-le-moi.
  Ne modifiez pas le code vous-même : je corrigerai côté développement.

## Test court (15-30 minutes, PAS de backtest long)
1. Ouvrez un graphique XAUUSD en M5 sur un compte démo (n'importe quel broker démo).
2. Glissez l'indicateur « VEX\VEX_Measure » sur le graphique. Laissez les paramètres par défaut.
3. Ouvrez l'onglet « Experts » (boîte à outils, Ctrl+T) et vérifiez :
   - aucun message d'erreur rouge au chargement ;
   - à chaque nouvelle bougie M5, le journal peut afficher des lignes « VEX bar ... »
     (seulement si InpVerboseLog=true ; par défaut, seuls les ÉVÉNEMENTS « VEX EVENT ... » s'affichent).
4. Laissez tourner au moins quelques bougies M5 (15-30 min), y compris si aucun événement
   n'apparaît : l'absence d'événement est un résultat normal (le moteur détecte rarement).
5. Vérifiez qu'aucune position n'est ouverte (l'indicateur ne le peut pas — simple contrôle).

## Ce que je vous demande en retour (checklist de confirmation)
- [ ] Compilation : nombre d'erreurs / d'avertissements (ou le texte exact des erreurs).
- [ ] L'indicateur se charge sur le graphique sans erreur dans l'onglet Experts.
- [ ] Le journal réagit aux nouvelles bougies (ou reste silencieux sans erreur).
- [ ] Tout message inhabituel recopié tel quel.
Avec votre confirmation explicite, je lancerai l'ÉTAPE B (backtests
historiques longs et parité) dans l'environnement de développement.
Sans elle, la mission reste en attente — aucun test long ne sera lancé avant.
