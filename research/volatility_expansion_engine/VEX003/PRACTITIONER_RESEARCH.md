# RECHERCHE PRATICIENS — synthèse des expériences réelles
Sources : guides et retours documentés LuxAlgo (ATR expansion),
ChartMath (ATR Expansion Break backtesté), PropLedger (bandes ATR),
guides TTM Squeeze, littérature TradingView sur le repainting
(URL complètes dans RESEARCH_PAPER_DATABASE et les bases CSV).
Niveau de preuve : C (rapporté) sauf mention contraire — aucun de
ces retours n'est une démonstration.

## Ce que les praticiens font réellement
1. Squeeze (Bollinger dans Keltner) : compression = condition
   d'armement, jamais entrée ; l'entrée attend LA SORTIE du
   squeeze. Leçon récurrente : « traiter chaque squeeze déclenché
   comme une entrée » est l'échec commun n°1, surtout en basse
   unité de temps où le taux de faux signaux grimpe.
2. ATR expansion/contraction : lire le RATIO (TR de la barre /
   ATR courant ; ATR court / ATR long) plutôt que le niveau brut ;
   classer l'état (expansion fraîche vs mature — comportement
   différent documenté) ; croiser avec BandWidth : quand les deux
   vues divergent, c'est presque toujours un gap que seul le true
   range a capturé.
3. Percentile de volatilité : un même niveau d'ATR peut être haut
   ou bas selon l'historique récent de l'instrument — les
   praticiens expérimentés rangent avant de juger (converge avec
   nos percentiles conditionnels VEX-002, niveau B).
4. Confirmation externe obligatoire : structure rompue, tendance
   de l'unité supérieure, ou volatilité « vraiment morte » avant —
   jamais le seul signal de volatilité (volatilité ≠ direction :
   consensus absolu des sources, niveau A pour le principe).
5. Seuils : « il n'existe pas de seuil universel » (LuxAlgo) —
   les multiples (1,5x, 2x) sont des paramètres à justifier par
   instrument et unité de temps, pas des constantes.
6. Saisonnalité intraday reconnue par les praticiens eux-mêmes :
   les lectures ATR brutes tombent au déjeuner et montent à la
   clôture « par le seul effet de l'horloge » — solutions :
   comparer les mêmes créneaux, ou des baselines par session.
   C'est exactement le confondant F1 de VEX-001, confirmé terrain.
## Ce qui les fait échouer (détail dans FAILURE_CASES_DATABASE)
Repainting et lookahead d'unité supérieure (TradingView estime
>95 % des indicateurs repeignent sous une forme ; request.security
sans décalage = fuite de futur pure) ; signaux sur bougie en
formation ; expansions d'annonce prises pour des régimes ;
filtres empilés jusqu'au surajustement ; aucune gestion du
« déjà parti » (expansion mature tradée comme fraîche).
