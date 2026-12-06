# ER001_PREVIOUS_META_ALPHA_RESEARCH_AUDIT — audit des recherches antérieures (originaux)
Documents accessibles et effectivement relus/vérifiés : M2-001
(dossier complet, dont PRIMARY_CANDIDATE relu dans le fichier) ;
rapports finaux FA-002, IC-002, MRE-001, FA-004 ; préenregistrements
et inscriptions au registre (seq 758–805) ; rapport d'arrêt PANEL-C1.
Aucun document requis n'est introuvable ; rien n'a été inventé.
Réponses obligatoires :
1. Familles étudiées : volatilité (VEX), niveaux balayés (FA-A/B),
   acceptation temporelle + revisite (FA-C opérationnalisée FA-004),
   impulsion (IC), déviation/référence (MRE), momentum lent
   (PANEL-C1, gelé non testé), cartographie moteur 2 (M2-001).
2. Mécanismes testés : rejet de niveau, suivi de trajet efficace,
   résorption vers référence, non-acceptation temporelle, revisite.
3. Hypothèses rejetées (mesurées, XAUUSD M5 CFD, mêmes données) :
   fade post-réintégration (−3,88 bp OOS), fade post-non-acceptation
   (−5,11), suivi d'impulsion (−3,13), fade de déviation (−1,13) ;
   famille FA FERMÉE (FA-004, critère figé déclenché).
4. Données utilisées : M1 bid/ask XAUUSD 2021–2026 non contigu
   (239 328 M5), spreads mesurés ; D1 multi-marchés collectées pour
   PANEL-C1 jamais lues par un signal.
5. Spécifique XAUUSD M5 : tous les résultats directionnels négatifs
   ci-dessus ; l'amplitude post-événement y est large et symétrique
   (MFE/MAE ≈ +20/−22 bp) sans reste directionnel net stable.
6. Limites CFD : pas de carnet, pas de flux signé, tick volume
   PARTIEL, fuseau non confirmé, barres figées 24–43 %, spreads
   post-événement élargis mesurables mais slippage inconnu.
7. Event Reaction déjà évoqué : M2-001 (candidat principal, sous
   condition d'audit calendrier) ; mentions d'étiquette « annonce »
   en FA-002/IC-002/MRE-001 toujours en proxy spread, jamais mesurées.
8. Nouveauté réelle d'ER : l'événement EXOGÈNE daté et typé (et, si
   disponible, la surprise) comme variable de sélection — aucune
   famille antérieure n'a conditionné sur une cause datée.
9. Risques de duplication : IC (impulsion post-annonce déguisée) —
   test constructible écrit en POST_NEWS_MOMENTUM_REVIEW ; VEX
   (l'annonce comme simple déclencheur d'expansion : si l'étiquette
   calendrier n'ajoute rien aux états VEX, pas de moteur) ; MRE
   (fade du spike = sur-réaction renommée).
10. Contribution indépendante possible : une couche d'ÉVÉNEMENTS
    datés qui (a) explique une partie des expansions VEX, (b) impose
    l'abstention pendant les fenêtres inexécutables, (c) ne produit
    une hypothèse directionnelle que si la phase post-digestion,
    conditionnée par la surprise, diffère des impulsions ordinaires.
