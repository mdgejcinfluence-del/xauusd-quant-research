# RÉFÉRENCE RETENUE — Buy & Hold or (décision du 2026-11-13)
Décision utilisateur : retenir la « stratégie » qui a fait +88,3 %
dans FIBO-126. Consignation honnête de son statut, décidée avec
l'utilisateur en connaissance de cause.

## Ce que c'est, exactement
Acheter l'or et le détenir. Aucun signal, aucun timing, aucun
paramètre. Dans FIBO-126 (registre 747) : **+88,3 % sur les 34 mois
discontinus disponibles (2021-2026)** contre +13,7 % pour la
stratégie Fibonacci au même risque nominal. Recalcul de contrôle :
+87,7 % en enchaînant les segments (écart = méthode d'agrégation),
par année : 2021 +6,5 % ; 2022 +5,8 % ; 2023 +12,4 % ; 2024 +12,4 % ;
2025 +25,3 % ; 2026 +5,2 % (segments partiels). Prix : 1 898 → 4 541.

## Son statut officiel dans ce projet
**RÉFÉRENCE RETENUE — PAS UN EDGE VALIDÉ.** `profitable_edge=False`
reste en vigueur. Trois raisons, écrites noir sur blanc :
1. **C'est du bêta, pas un avantage** : le résultat dépend entièrement
   de la hausse historique de l'or 2021-2026 (déficits, banques
   centrales, géopolitique). Aucune information, aucun timing.
2. **Les données sont discontinues** : 34 mois présents sur 65 ; les
   mois manquants (dont des corrections) ne sont pas comptés. Le
   drawdown max mesuré intra-segments est **−26,5 %**, et c'est une
   borne OPTIMISTE (les trous sont ignorés). Historiquement, l'or a
   déjà perdu ~45 % entre 2011 et 2015 : détenir sans filet, c'est
   accepter ce scénario.
3. **Aucun forward test** : tout est rétrospectif sur une période
   choisie par l'histoire, pas par nous.

## Ce que « l'utiliser » peut vouloir dire ici (démo uniquement)
- C'est la référence que toute future stratégie or devra battre,
  nette de coûts, avant de mériter le mot « edge ». À ce titre, elle
  est retenue définitivement dans le protocole.
- Si l'utilisateur veut la suivre en pratique : **suivi en démo/
  simulation uniquement** (règle permanente du projet : aucun argent
  réel, aucun ordre, aucune connexion broker), avec journal des
  prix d'entrée et du drawdown vécu. Un tel suivi démarrerait une
  horloge forward propre — la seule façon de transformer un jour
  cette référence en décision documentée.
- En prop firm, attention : le buy & hold n'y a aucun sens tel quel
  (perte journalière −4/5 % intrajournalière : le DD intra-segment de
  −26,5 % contient nécessairement des jours < −4 %, mort du compte).
  Cette référence vaut pour de l'investissement sans limite
  journalière, pas pour un challenge.

## Ce qui est figé
Aucune variante ne sera testée sous ce statut (pas de « buy & hold
avec stop », pas de « buy & hold filtré MA200 » déguisé en référence :
ce seraient de nouvelles stratégies, à préenregistrer comme tests).
Le buy & hold or reste le benchmark officiel du projet.
