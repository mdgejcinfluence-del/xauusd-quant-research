# META ALPHA FTMO V1 — rapport de correction C02

**Capture Windows avant correction :** 24 errors, 6 warnings.  
**Statut après modifications locales :** corrections source appliquées; `COMPILED=NOT_VERIFIED` (pas de MetaEditor dans le sandbox). Le screenshot initial n'est pas un journal de compilation post-correction. Aucun `.ex5` n'est produit.

## Causes racines identifiées

1. **`Engines.mqh`, calendrier.** `datetime` est un type natif MQL5 et les déclarations `datetime from` restent valides. L'erreur venait de l'accès à `values[i].datetime`: `MqlCalendarValue` expose son horodatage sous le membre `.time`. L'accès est corrigé en `values[i].time`; le calcul des minutes reste entier et basé sur les timestamps du calendrier.
2. **`Execution.mqh`, remplissage.** `SYMBOL_FILLING_RETURN` n'est pas un flag de `SYMBOL_FILLING_MODE`. Le code utilisait également un choix codé en dur susceptible de ne pas correspondre au symbole. Une fonction `MA_SelectFillingMode` vérifie désormais le type BUY/SELL, `SYMBOL_ORDER_MODE`, `SYMBOL_FILLING_MODE` et `SYMBOL_TRADE_EXEMODE`. En `SYMBOL_TRADE_EXECUTION_MARKET`, elle choisit uniquement FOK/IOC annoncés par le symbole et refuse si aucun n'est autorisé; elle ne retourne jamais `ORDER_FILLING_RETURN` pour ce mode. Pour REQUEST/INSTANT/EXCHANGE, elle privilégie un flag FOK/IOC annoncé et utilise `ORDER_FILLING_RETURN` seulement si aucun de ces flags n'est annoncé. Toute propriété absente, type non géré ou mode inconnu donne un refus explicite avant `OrderCheck`/`OrderSend`.
3. **Erreurs dans le principal.** `CountMaPositions`, `HasForeignPositions` et `Send` sont bien définies sur `MA_ExecutionEngine` dans `Execution.mqh`. Les appels du principal correspondent aux signatures. Elles sont attribuables aux erreurs en cascade tant que le module Execution ne pouvait pas être analysé; cela doit être confirmé par le prochain F7. Aucune fonction fictive n'a été ajoutée.
4. **Avertissements.** La capture montre 6 avertissements, notamment des `expression has no effect` au milieu des erreurs de parsing. Impossible de déterminer depuis la capture seule lesquels sont secondaires et s'ils subsistent après correction; ne pas les déclarer résolus avant le prochain journal MetaEditor complet.

## Non-régression

Le calcul par `OrderCalcProfit`, refus si volume minimum trop risqué, détection des positions étrangères, `OrderCheck`, `OrderSend` et validation du retcode restent présents. Aucun changement aux paramètres de stratégie, règles Risk Manager, portes Gemini, mode OBSERVATION ou modes d'armement n'a été fait.

Contrôles automatisés locaux : **6 tests statiques PASS** sur arborescence/includes, gardes, membres calendrier, sélection de filling et marqueurs de sécurité. Ils ne compilent pas MQL5.

## Vérification requise sur Windows

Dans le terminal Windows, utilisez le paquet C02, avec `META_ALPHA` sous `MQL5/Experts` et `MQL5/Include` comme indiqué au guide. Ouvrez le principal, lancez F7 et copiez l'intégralité du journal, particulièrement toutes les erreurs et les 6 avertissements éventuels. Le statut reste `COMPILE_FAILED` jusqu'à compilation réelle avec **0 error, 0 warning**. Si des erreurs restantes apparaissent, corrigez à partir de la première nouvelle erreur; ne supprimez aucune protection. Mode OBSERVATION seulement après compilation.
