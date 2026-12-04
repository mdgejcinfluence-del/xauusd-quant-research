# ÉTUDE — Benjamin Deleuze (YouTube, 229 k abonnés) : stratégies dévoilées, extraction et niveau de preuve
Recherche documentaire : transcription de sa vidéo « J'ai Testé 100
Stratégies de Trading Populaires, Voici les 5 Meilleures » (4 oct.
2026, 40 k vues), blog de son partenaire commercial ProTradingLabs,
prop-radar.fr (relevés sourcés), LinkedIn. AUCUN test de stratégie
de notre part. Règle de lecture : il vend une formation
(ProTradingMastery™) et est partenaire de ProTradingLabs (journal/
EA payants) → tout résultat qu'il annonce est [C] marketing tant
qu'il n'est pas vérifiable par un tiers.

## 1. Ce qu'il prétend, ce qui est vérifiable
- Chaîne FTMO-centrée (formation FTMO dédiée, interview du « n°2
  FTMO » Ricardo de ProTradingLabs) — relevé indépendant
  [1](https://prop-radar.fr/influenceurs/benjamin-deleuze).
- « ProTradingMastery a généré plus d'1 M€ de payouts prop firms en
  2025 » (LinkedIn, auto-déclaré, vidéo de preuve « à venir » avec QR
  codes) : **non vérifié à ce jour**. Aucun Myfxbook/Darwinex public
  trouvé pour Benjamin Deleuze lui-même. Trustpilot 4,9/5 (659 avis)
  mesure la satisfaction d'élèves, pas la rentabilité.
- Ce qui est en sa faveur : son discours public est inhabituellement
  proche de nos standards — « ce n'est pas vrai que toute stratégie
  marche », backtest ≥100-200 trades avec coûts, règle cochable ou
  rien, 3 mois de démo, journal, ne conclure sur rien sous 100 trades
  [2](https://protradinglabs.com/blog/creer-strategie-de-trading).

## 2. Les stratégies extraites (règles telles que dévoilées)
### S1 — Fibonacci 38,2, or, M45, LONG seul, RR 3 (sa n°1)
Transcription vidéo [3](https://www.youtube.com/watch?v=wf1q_e01ZQ8) :
scanner automatique trace le Fibonacci sur le dernier swing (0/100) ;
condition : tendance haussière (plus hauts/plus bas croissants) ;
entrée : une bougie M45 touche le niveau 38,2 et clôture au-dessus →
achat à la clôture ; objectif = 3× le risque à chaque trade. Les
commentaires confirment : « la 1re et la 4e (Fibonacci et VWAP) sont
les plus stables statistiquement ». **C'est la seule stratégie
entièrement mécanisable telle que dévoilée** (il manque : définition
exacte du stop — vraisemblablement sous le swing/100 — et paramètres
du scanner).
⚠️ Notre lecture : long-seul sur l'or en M45 pendant la plus forte
hausse historique de l'or = la prime directionnelle fait une partie
inconnue du résultat (un commentaire d'abonné le note aussi). Un
backtest qui ne sépare pas « effet stratégie » et « effet marché
haussier » ne prouve rien — exactement le piège buy & hold que nous
mesurons depuis le test 113.

### S2 — Croisement de moyennes mobiles ; S3 — Divergence RSI ; S4 — VWAP
Citées comme survivantes des 100 testées. Résumés chiffrés publics
(blog partenaire) : croisement MA ≈ 800 trades, DD ≈ 14 % ;
divergence ≈ 343 trades, DD ≈ 6 % [4](https://protradinglabs.com/en/blog/optimize-trading-strategy).
**Paramètres exacts non publics** (périodes MA, définition de la
divergence, bandes VWAP) : ils vivent dans ses « scanners »
téléchargeables via commentaire épinglé et sa formation. Non
testables en l'état sans inventer les paramètres — ce que nous ne
faisons pas.

### S5 — Sa « double structure » personnelle (discrétionnaire)
Décrite dans le blog partenaire : plan à **9 confirmations cochées
ou pas de trade** ; analyse H4, entrée M30, cassure de structure puis
retour sur zone, sessions Londres/New York uniquement, stop sous le
dernier plus bas, cible ≥ 2R, stop à l'entrée à +1R, jamais d'ajout
en perte [5](https://protradinglabs.com/en/blog/trading-plan). C'est
du break-retest multi-confluence manuel : cohérent avec ce que les
traders financés déclarent (étude précédente), mais **non mécanisable
sans arbitraire** — c'est un cadre de lecture, pas une règle.
Il promeut aussi une stratégie swing indices « IVC » (payante, règles
non publiques) et une ancienne « OPR 15h45-17h30 » citée par un abonné.

## 3. Le défaut méthodologique central de son test « 100 stratégies »
Garder les 5 meilleures de 100 backtests sur les mêmes données, c'est
exactement le biais de sélection que notre correction de multiplicité
combat depuis 125 tests : sans segment vierge ni correction, les
« 5 meilleures » contiennent mécaniquement des gagnantes de loterie.
Ses propres garde-fous (plusieurs périodes, ≥100 trades) réduisent le
problème sans le résoudre. Ses chiffres (DD 6-14 %) sont invérifiables
: ni code, ni données, ni coûts détaillés publics. C'est meilleur que
la moyenne YouTube ; ce n'est pas une preuve.

## 4. Ce qu'on peut en tirer pour nous
1. **Testable immédiatement, sans rien inventer** : S1 (Fibonacci
   38,2 or M45 long seul RR3). Notre protocole peut trancher ce qu'il
   ne tranche pas : comparaison au buy & hold or sur la même période,
   coûts réels modélisés, années baissières de l'or séparées,
   p corrigé (ce serait le test 126). Si S1 ne bat pas « acheter
   l'or et attendre », la stratégie est un emballage du bêta.
2. S2/S3/S4 : inexploitables sans ses paramètres (payants). Chercher
   à les deviner = inventer une stratégie en lui donnant son nom.
3. S5 confirme notre étude précédente : les gagnants déclarés font
   du break-retest multi-confirmations avec risque 0,5-1 %, BE à +1R,
   sessions fixes — la version mécanique la plus proche (ORB-125,
   rejeté de justesse) reste notre meilleur profil historique.
4. Aucun élément ne justifie de payer sa formation pour « les
   stratégies » : la seule entièrement publique est S1, et elle est
   testable gratuitement chez nous en une session.
