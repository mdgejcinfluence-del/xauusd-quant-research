# RAPPORT FINAL DU PROJET META ALPHA
### De « copier un trader gagnant » à la réponse honnête : aucun avantage démontré, et ce qu'il reste à faire
Français simple. Aucun nouveau test, aucun nouveau calcul dans ce
document : uniquement le registre du projet (769 entrées, chaîne
vérifiée), les rapports et les journaux déjà produits. Un échec est
écrit comme un échec. Aucun argent réel n'a été engagé dans les
tests de ce projet. Démo uniquement.

## Table des matières
- [0. Résumé d'une page](#0-résumé-dune-page)
- [1. Mon objectif et où j'en suis](#1-mon-objectif-et-où-jen-suis)
- [2. Tout ce qui a été fait](#2-tout-ce-qui-a-été-fait)
- [3. Les résultats clés, avec leurs limites](#3-les-résultats-clés-avec-leurs-limites)
- [4. Les pistes à ne plus parcourir](#4-les-pistes-à-ne-plus-parcourir)
- [5. Les pistes encore ouvertes](#5-les-pistes-encore-ouvertes)
- [6. Les leçons apprises](#6-les-leçons-apprises)
- [7. Les challenges prop firm](#7-les-challenges-prop-firm)
- [8. Arbre de décision](#8-arbre-de-décision)
- [9. Risque en argent réel : ma copie actuelle du trader](#9-risque-en-argent-réel--ma-copie-actuelle-du-trader)
- [10. Annexes](#10-annexes)

---

## 0. Résumé d'une page
**Mon objectif de départ** : comprendre pourquoi un trader copié
gagnait, reproduire sa méthode, puis la transformer en algorithme
capable de valider un challenge de prop firm (une entreprise qui
« prête » un gros compte fictif contre un examen payant) et générer
un revenu.

**Ce qui a été trouvé** : 127 stratégies testées avec des règles
écrites avant les calculs, des coûts déduits, et une correction
pour le nombre d'essais. **Aucune n'a démontré un avantage.**
Plusieurs petits effets existent « en brut » (avant coûts), mais ils
sont de la taille des coûts qu'on n'a jamais pu mesurer. Le compte
rendu le plus important du projet n'est pas une stratégie : c'est la
liste précise des raisons pour lesquelles ça ne marche pas.

**La réponse honnête en 10 lignes** :
1. Le trader copié gagnait par sa structure (tenir les pertes, couper les gains), pas par un timing reproductible : son timing ne bat pas le hasard (mesuré).
2. Dès qu'on met de vrais stops à cette mécanique, l'avantage tombe à zéro.
3. Tous les signaux intrajournaliers testés meurent dès que le coût dépasse ~3 points de base (0,03 %).
4. La seule chose qui bat le marché dans nos tests, c'est le marché lui-même (acheter et garder l'or ou l'indice).
5. En challenge, ce qui tue n'est pas la stratégie : c'est la limite de perte journalière, touchée en pleine journée (61 à 82 % des échecs).
6. On peut passer un challenge sans avantage, par chance et bon dimensionnement — mais pas en vivre : le compte financé meurt ensuite (survie à 6 mois : 4 à 19 % sans avantage).
7. ORB-125, notre meilleur candidat, a échoué hors échantillon et est archivée, close, à ne pas retester.
8. Le « tendance lente » (suivre la moyenne à 200 jours) ne bat l'achat simple qu'en perte maximale divisée par deux, pas en gain.
9. Il reste une vraie question jamais testée proprement : la tendance sur des marchés jamais regardés (PANEL-C1, préenregistré, non lancé).
10. Et deux mesures jamais prises : le coût réel chez le broker (spread et swap) et les règles officielles exactes de la firme visée.

**Décision recommandée** : ne rien acheter (ni challenge, ni
formation). Si l'envie de continuer existe, le chemin le mieux
soutenu par les données est le compte personnel prudent avec le
filtre de tendance lente en démonstration 3 mois — en sachant qu'il
rapporte moins que l'achat simple et sert à limiter les pertes, pas
à battre le marché. Tout le reste est soit fermé (preuves à
l'appui), soit en attente d'une mesure (coût réel) ou d'une décision
(PANEL-C1).

---

## 1. Mon objectif et où j'en suis
| Étape de l'objectif | État | Pourquoi (source) |
|---|---|---|
| Copier le trader gagnant et comprendre ses entrées | **Non atteint** | Sur 397 trades réels relevés, aucune méthode n'a prédit ses entrées mieux que le hasard (AUC ≤ 0,80, hasard au 46e percentile). Ses gains venaient de la structure de ses positions, pas du moment d'entrée (campagne TRADER_003, registre Phases copieur) |
| Transformer sa mécanique en algorithme à risque défini | **Non atteint** | La même mécanique avec de vrais stops donne une espérance ≈ 0, et négative hors échantillon en 2026 (RISQUE-DEFINI-V1, ALGO V1 ; grid hors-échantillon −63,9 %) |
| Créer mon propre algorithme rentable | **Non atteint** | 127 tests préenregistrés, 0 validé. `profitable_edge=False` sur tout le registre (769 entrées) |
| Valider un challenge en 2 mois, puis 4, puis 6 mois | **Abandonné (délais)** puis **non atteint (fond)** | Les simulateurs montrent qu'un challenge « rapide » exige un levier qui tue par la perte journalière ; le seul design survivant (ORB-125) passait en médiane 7,5 mois en simulation… avant d'échouer hors échantillon (CHALLENGE-127, ORB125-CLOTURE, registre 767) |
| Un outil qui trouve des avantages tout seul (edge_finder) | **Construit, inutilisable pour conclure** | Auto-validation : 0 faux positif sur 1 000 répétitions, mais puissance trop faible (fiable seulement pour des effets ≥ +0,2R avec ~20 ans de données) et compteur de 127 tests déjà consommés (registre 755-757) |
| Décider du « choix 2 » (acheter le challenge Hyper Growth pour ORB-125) | **Décidé : NON** | Critère fixé d'avance non rempli : avantage hors échantillon négatif, coût réel jamais mesuré (CLOTURE_ORB125.md, registre 767) |

---

## 2. Tout ce qui a été fait
| Campagne | Question | Données (marché, période, volume) | Règle | Résultat après coûts | vs hasard | Verdict | Ce qu'on a appris |
|---|---|---|---|---|---|---|---|
| Copy trading / grid (TRADER_003) | Peut-on dater et reproduire les entrées du trader copié ? | XAUUSD, relevé réel 397 trades ; corpus 685 M de ticks 2010-2026 | Grille de positions sans stop (sa mécanique relevée) | Copieur réel : +8 125 $ mais perte flottante vécue −2 277 $ ; timing : AUC ≤0,80 | 46e percentile | Non reproductible | Le gain est structurel (tenir les pertes), le risque est caché dans les positions ouvertes |
| Risque défini XAUUSD (RISQUE-DEFINI-V1, ALGO V1) | La même idée avec de vrais stops gagne-t-elle ? | XAUUSD tick 2010-2026 | Entrées type copieur + stop/objectif fixes | Espérance ≈ 0 ; 2026 : 8 mois sur 8 négatifs ; grid flottante −63,9 % hors échantillon | ≈ hasard | Rejeté | Le stop réel supprime exactement ce qui faisait gagner |
| Microstructure MA-058→071 (~30 familles) | Un signal à la minute prédit-il la suite ? | XAUUSD tick et 1 min | Impulsions, contractions, asymétries, horaires, séquences… | Meilleur cas isolé : PF 1,81 mais drawdown −46 ; AUC finale 0,549 | ≤ hasard | Rejetés / voie fermée | À 1 minute, le bruit + les coûts dépassent tout ce qu'on a testé |
| Fade USTECH | Le retournement après « auction ratée » paie-t-il ? | USTECH 1 min, 2022-2026 (56 mois) | Règle de fade figée | **Zéro signal généré** | n/a | Rejeté | La configuration cherchée n'existe pas dans ces données |
| R1/R2/R3 (USTECH-R123) | 3 règles intrajournalières figées survivent-elles au test lu une fois ? | USTECH 1 min 2022-2026 | Cassure de range filtrée ; RSI2/VWAP ; fin de séance | R1 : −0,094R en test ; survie seulement si coût ≤3,4 bp | Sous le seuil corrigé | Rejetés | L'intraday meurt par les coûts avant même le hasard |
| Calendrier C1/C2/C3 (CAL-110/111/112) | Des effets de jour/heure existent-ils ? | USTECH 1 min 2022-2026 | 3 règles figées | −0,229R, −0,424R, −0,322R | Négatif | Rejetés | Aucun effet de calendrier exploitable après coûts |
| MA200 / tendance (TREND-113) | La tendance lente bat-elle l'achat simple ? | USTECH D1 2012-2026 | Long si clôture > MA200, sinon à plat | Test : +70,2 %, DD −10,4 % contre achat simple +57,0 %, DD −37,4 % ; instable si on passe à MA250 | — | Rejetée comme preuve (gardée comme fiche compte personnel, voir §5) | La seule règle qui améliore le couple gain/perte max — sans être prouvée |
| Portefeuilles & simulateurs challenge (PROPFIRM-114, 115/116/117, LIBRE-119/120) | Bien dimensionner fait-il passer un challenge ? | USTECH, US500, DAX, USDJPY D1 2012-2026 | Tendance + cible de volatilité, fenêtres de challenge simulées | Probabilité de passage 10-22 % ; **échecs par la perte journalière : 61-82 %** ; indices corrélés 0,7-0,9 | Hasard 14-19 % | Rejetés | La perte journalière intrajournalière est LA contrainte ; diversifier des indices ne diversifie presque rien |
| A+B (AB-118) | La réversion courte (RSI2) en tendance a-t-elle un avantage ? | 4 marchés D1, segment test lu une fois | Acheter RSI2<10 quand prix > MA200, sortie courte | +0,088R, PF 1,51 ; mais 2018 : −0,18R, 2022 : −0,45R | 80,9e percentile (il fallait ≥90e) ; p≈0,040 | Rejeté | Le signal d'entrée le plus « réel » du projet — trop petit et trop dépendant des années pour être prouvé |
| Classiques publiés (CLASSIQUES-121/122/123) | Les stratégies des livres marchent-elles ici ? | 4 marchés D1 2012-2026 | Paramètres d'origine, zéro réglage | Suivi de tendance : −8,4 % ; double momentum : +43,9 % (Sharpe 0,25 contre 0,69 à l'achat simple) ; paires : −32,9 % | p=0,41 | Rejetés | Sur 4 CFD corrélés, les classiques ne battent pas l'achat simple |
| Prime nocturne (OVERNIGHT-124) | Garder l'indice la nuit paie-t-il ? | USTECH 1 min, 1 485 nuits 2022-2026 | Long de la clôture US à l'ouverture suivante | Brut +5,68 bp/nuit (p=0,0042) ; à 5 bp de coût : p=0,376 | Seuil exigé 0,0004 | Rejeté | Effet réel en brut, exactement de la taille du coût inconnu |
| ORB-125 (+ CHALLENGE-127, VERIF-127, EA, forward) | Une cassure d'ouverture prudente passe-t-elle un challenge ? | USTECH 1 min 2022-2026, 1 045 trades ; rejeu robot juin-déc. 2026 : 110 trades | Range 9h30-9h59, entrée 1re clôture après 10h au-delà, stop opposé, sortie 15h59, 1/jour, risque 0,5 % | Backtest : +0,074R à 2 bp, **p=0,035** (seuil 0,0004) ; hors échantillon : voir §3 | p=0,035 | **Rejetée comme avantage ; piste close et archivée (registre 767)** | Le dimensionnement neutralise la perte journalière, mais il faudrait ~1 960 trades pour prouver +0,074R |
| Fibonacci vendeur (FIBO-126) | La stratégie Fibonacci or d'un influenceur bat-elle l'or gardé ? | XAUUSD 1 min bid/ask, 34 mois, 194 trades | Achat sur retracement 38,2 %, objectif 3R, spread réel payé | +0,139R, compte +13,7 % ; **or gardé : +88,3 %** sur la même période | p=0,130 | Rejetée | Positive, mais 6 fois moins bien que ne rien faire |
| Outil edge_finder + auto-validation | Industrialiser la recherche sans faux positifs ? | Données synthétiques + rejeu des verdicts connus | 6 modules, bibliothèque fermée de 7 signaux, compteur hérité de 127 tests | Faux positifs 0 % (1 000 répétitions) ; fiable seulement ≥+0,2R avec ~20 ans ; MA200 rejugée « non concluant » | n/a | Utilisable avec limites | L'outil est propre mais faible ; le compteur de tests passés est un handicap permanent |
| Étude des challenges (ETUDE-PASSAGE-PROP) | Comment des traders passent-ils, en vrai ? | Sources externes classées + calculs purs (6 000 chemins simulés par cas) | Aucune règle de trading | Sans avantage : probabilité de passage 1,5-35 % selon la mise et le règlement ; espérance −282 à −509 $ par tentative de 540 $ | Voir §7 | Étude close | Passer = variance + règlement ; durer = avantage |
| EA MQL5 ORB-125 (v2) | Exécuter ORB-125 en démo automatiquement | Code MT5, compilé chez l'utilisateur : **0 erreur, 0 avertissement** | Règle ORB-125 inchangée, garde-fous ajoutés (perte jour 2 %, DD 4 %) | Jamais exécuté chez un broker (le forward a été un rejeu Python, voir §3) | n/a | Livré, piste archivée avec ORB-125 | Le code est prêt ; c'est la stratégie qui ne l'est pas |
| Tendance lente, fiche compte personnel (TENDANCE-LENTE) | Le filtre MA200 + volatilité cible vaut-il le coup hors challenge ? | USTECH + US500 D1 2012-2026, financement simulé 3/5/7 % | Règle figée, rebalancement au seuil de 10 % | USTECH : +121 % (fin 5 %, coût 2 bp), DD −17,6 % contre achat simple net +504 %, DD −38,3 % (registre 769) | Données déjà lues | **Non concluant** (fiche de confort, pas une preuve) | Elle divise la perte max par ~2 et le gain par ~4 |

---

## 3. Les résultats clés, avec leurs limites
### Ce qui est ÉTABLI (confiance haute, plusieurs campagnes convergent)
| Fait | Chiffres | Confiance |
|---|---|---|
| La perte journalière intrajournalière tue les challenges | 61-82 % des échecs dans nos 5 simulateurs ; 71-79 % dans les données publiées par les firmes | Haute |
| Aucun signal à 1 minute testé ne survit à ~3 bp de coût | Survie maximale mesurée : 3,4 bp (R1) ; C1-C3 entre −0,23R et −0,42R | Haute |
| L'achat simple (or, indices) bat presque toutes les règles testées | Or +88,3 % contre +13,7 % (FIBO) ; indices : Sharpe 0,69 contre 0,25 (double momentum) | Haute |
| Risquer ≤0,5 % par jour rend la perte journalière presque inoffensive | Pire jour ORB-125 : −1,13 % ; pire jour du rejeu robot : −0,5 % | Haute |
| Des petits effets bruts existent | Nocturne +5,68 bp/nuit ; ORB +0,116R brut ; RSI2-en-tendance +0,088R | Moyenne (brut seulement) |
| Le timing du trader copié ne se reproduit pas | AUC ≤0,80, hasard au 46e percentile, 397 trades | Haute |

### Ce qui n'est PAS établi
| Affirmation | Pourquoi ce n'est pas établi |
|---|---|
| Le moindre de ces petits effets gagne de l'argent après coûts réels | p = 0,376 (nocturne à 5 bp), 0,035 (ORB), 0,040 (RSI2) contre des seuils corrigés ≤0,0004 ; coût réel jamais mesuré |
| Un effet persiste dans le futur | RSI2-en-tendance perd en 2018 et 2022 ; ORB-125 perd en 2026 ; tendance lente instable au changement de moyenne (MA250 la rejette) |
| La tendance lente « marche » | Données déjà lues par 6 campagnes ; rejugée « non concluant » deux fois (TREND-113, edge_finder) |
| Une firme précise paiera longtemps | Plaintes documentées de refus au premier gros paiement et de règles appliquées après coup (étude des firmes du projet) ; aucun contrat lu sur source officielle pour une firme choisie |

### Ce qui est IMPOSSIBLE à savoir avec nos données (des prix, rien que des prix)
Le coût réel chez un broker (spread aux vraies heures, swap) ; l'effet
des annonces économiques (pas de calendrier) ; ce qui se passe dans le
carnet d'ordres (invisible en CFD) ; si une firme paiera ; si le trader
copié « savait » quelque chose (prouvé négativement : non décelable).

### Décomposition d'ORB-125 (demandée, chiffres du registre)
| Morceau | Chiffre | Source |
|---|---|---|
| Backtest 2022-2026, 1 045 trades | Brut +0,116R/trade ; **+0,074R après 2 bp**, PF 1,15, p=0,035 (seuil corrigé 0,0004 : non significatif) ; à 5 bp : +0,010R | orb125_resultats.json |
| Ce que le backtest ne dit pas | Données USTECH déjà regardées par des études avant la règle : pas une validation indépendante (déclaré dès la spec, registre ORB-125) | SPEC_ORB_125.json |
| Rejeu « forward » juin-déc. 2026, 110 trades | **−12,57R au total ; solde simulé 5 000 $ → 4 657 $ (−6,85 %)** ; plancher de challenge −6 % franchi le 2026-09-01 ; cible +10 % jamais dépassée (+3,5 % max) | reference_robot_2026-06_aujourdhui.csv |
| dont juin-août 2026 | **Période déjà vue par le backtest, donc PAS hors échantillon** : 58 trades, −11,25R (−0,194R/trade) | CLOTURE_ORB125.md |
| dont sept.-déc. 2026 | **Seule période vraiment hors échantillon** : 52 trades, −1,32R, **−0,026R/trade brut** (−0,067 à 2 bp), **IC95 [−0,34 ; +0,29]** | CLOTURE_ORB125.md |
| Ce que le hors échantillon permet de conclure | Aucun avantage démontré ; l'estimation est négative dès 2 bp de coût ; le critère d'achat fixé d'avance (coût ≤3 bp ET espérance positive) échoue deux fois | Registre 767 |
| Ce qu'il ne permet PAS de conclure | Que l'effet soit exactement zéro : 52 trades ne détectent qu'un effet ≥ ~0,31R ; l'intervalle contient zéro et du modérément positif | CLOTURE_ORB125.md |
| Nature exacte de ce « forward » | **Rejeu Python de la logique de l'EA sur prix Dukascopy (bougies 1 min), coût appliqué 0 bp**, exécution simulée à l'ouverture de la barre suivante. **Ce n'est pas une exécution MT5 réelle** : l'EA compilé n'a jamais tourné chez un broker, le spread et le swap réels n'ont jamais été mesurés | REFERENCE_ROBOT_2026-06_08.md |

---

## 4. Les pistes à ne plus parcourir
| Piste fermée | Pourquoi | Preuve chiffrée | Temps économisé |
|---|---|---|---|
| Valider un challenge « rapidement » (2-4 mois) avec des prix seuls | La vitesse exige du levier ; le levier rapproche le pire jour de la limite journalière ; on meurt avant la cible | À dimensionnement « pour la cible » : 61-82 % d'échecs par le jour ; probabilité de passage ≈ hasard (14-19 %) | Des mois par firme tentée |
| L'intraday 1 minute (nouveaux signaux or/indices) | Le meilleur effet brut ≈ le coût d'un aller-retour | Survie ≤3,4 bp ; ~30 familles testées, AUC finale 0,549 | 6-12 mois |
| Les grids/martingales sans stop | Petits gains répétés contre une perte rare et énorme ; un seul jour tue un compte de challenge | 190/191 paniers gagnants chez le copieur, mais perte flottante −2 277 $ vécue et −63,9 % hors échantillon ; avec stops : espérance 0 | Le prix de plusieurs comptes |
| Retrouver le timing d'un trader par ses trades | L'information n'y est pas : prouvé sur les vraies données | AUC ≤0,80, hasard au 46e percentile (397 trades) | 4+ semaines déjà dépensées une fois |
| Les petits effets (< 2× le coût plausible) | Indiscernables du hasard à nos volumes ; 1-2 bp d'erreur de coût les inversent | Nocturne : réel en brut, zéro à 5 bp ; ORB hors échantillon : −0,067R à 2 bp | Des années de forward illusoire |
| Toute recherche sur des données déjà lues (USTECH, or, USDJPY) | Tout y a été regardé ≥6 fois ; un « nouvel » effet y serait de la relecture déguisée | Compteur à 127 tests ; seuils de signification à 0,0004 | Tout le budget futur |
| Optimiser des paramètres (200 j → 250 j, RSI 10 → 5…) | Chaque variante consomme le compteur et sélectionne le bruit | RSI<5 : −0,001R contre +0,088R à <10 ; MA250 a fait échouer TREND-113 | Un temps infini de « presque » |
| ORB-125 sous toutes ses formes | Testée, forwardée en rejeu, échouée hors échantillon, critère d'achat non rempli | §3 : −0,067R/trade à 2 bp hors échantillon ; P(passage) recalculée 6-9 % ; **archivée (registre 767), ne pas modifier, ne pas retester** | La tentation permanente du « presque » |
| Les stratégies vendues (influenceurs, formations) | 56 % des finfluenceurs étudiés font perdre leurs suiveurs (étude académique) ; zéro track record audité | La Fibonacci « star » : +13,7 % contre +88,3 % pour l'or gardé | Le prix des formations |
| Brûler le segment scellé pour une petite hypothèse | Il ne peut détecter qu'un effet ≥ ~0,24R ; nos effets espérés font ~0,1R | Virginité déjà entamée (seul EURUSD encore propre) | La seule fenêtre vierge du projet |

---

## 5. Les pistes encore ouvertes
| Rang | Piste | Coût en temps | Probabilité honnête de succès | Au mieux, elle apporte |
|---|---|---|---|---|
| 1 | **Compte personnel + filtre tendance lente** (fiche faite, registre 768-769) : démo 3 mois, journal du financement réel | 3 mois de suivi léger (1 décision/jour) | Ce n'est pas une recherche d'avantage : réussite = exécution fidèle et DD vécu ~moitié moindre ; probabilité de battre l'achat simple en gain : faible (contraire à 15 ans d'historique lu) | Un compte qui survit aux années type 2022 (−6,5 % au lieu de −35,6 %), au prix d'un gain divisé par ~4 |
| 2 | **PANEL-C1** : tendance à 252 jours sur 10 marchés jamais regardés (préenregistré registre 758-759, qualité des données faite, test NON lancé) | Collecte longue (jours-semaines de calcul), puis une seule lecture | Survie au seuil fixé : estimée **25-40 %** (la littérature donne un Sharpe ~0,4 au suivi de tendance diversifié ; notre seuil exige ~0,55) | La première réponse propre à « la tendance marche-t-elle ailleurs que sur nos marchés lus ? » — dans un sens ou dans l'autre, elle clôt la question |
| 3 | **Mesurer le coût réel** : export MT5 spread + swap (USTECH, XAUUSD) aux heures de trading | 1 heure d'export, 1 session d'analyse | Ne « réussit » pas : elle tranche. Si le coût aller-retour ≤3 bp, 2-3 pistes fermées « faute de mesure » se rouvrent en discussion ; si ≥5 bp, elles sont mortes sans appel | Transforme des années d'incertitude en un nombre |
| 4 | **Segment scellé en réserve** : une seule lecture future, pour une hypothèse à gros effet (≥0,24R) qui n'existe pas encore | Une lecture, une fois | Faible en l'état : aucune hypothèse actuelle n'atteint l'effet détectable | Une assurance contre le regret : la seule donnée vierge du projet reste vierge |

---

## 6. Les leçons apprises
1. **100 % de paniers gagnants peut cacher un risque de queue** : le copieur fermait 190 paniers sur 191 en gain… pendant qu'une perte flottante de −2 277 $ dormait dans les positions ouvertes. Ce qui n'est pas fermé n'est pas gagné.
2. **Tester sur des données jamais vues, sinon on se ment** : ORB-125 « marchait » à +0,074R sur des données déjà regardées ; sur la seule période vierge : −0,026R/trade brut.
3. **Le nombre d'essais gonfle les faux positifs** : après 127 tests, un résultat « significatif à 5 % » n'a plus aucune valeur ; nos seuils réels sont à 0,04 %. La plupart des « stratégies qui marchent » sur internet sont ce phénomène.
4. **Le coût réel décide des petits effets** : l'effet nocturne (+5,68 bp) et ORB vivent ou meurent entre 2 et 5 bp — un nombre qu'on n'a jamais mesuré. Sans lui, débattre est inutile.
5. **Le timing du trader ne battait pas le hasard** : 397 trades, toutes méthodes, 46e percentile. Ses gains venaient de la structure (tenir les pertes), invisible dans les heures d'entrée.
6. **Un forward de 3 mois ne prouve rien** : 52 trades donnent un intervalle de confiance de ±0,32R. Il sert à mesurer l'exécution et les coûts, jamais un avantage.
7. **La perte journalière tue les challenges rapides** : 61-82 % des échecs, chez nous comme dans les données des firmes. Ce n'est pas la stratégie qui casse, c'est le dimensionnement dans la journée.
8. **Un backtest composé n'est pas un compte** : nos courbes « +43,9 % » supposent un réinvestissement parfait sans spread réel, sans swap, sans refus de paiement.
9. **« Positif » ne veut pas dire « utile »** : la Fibonacci gagnait +13,7 % pendant que l'or gardé faisait +88,3 %. Le bon adversaire d'une stratégie, c'est ne rien faire.
10. **La diversification d'indices est largement illusoire** : corrélations 0,7-0,9 ; en crise, tout baisse ensemble (le portefeuille 4 marchés passe le challenge à 12,7 %, moins bien que le hasard dimensionné).
11. **Écrire la règle avant de calculer change tout** : chaque campagne préenregistrée a produit un verdict net ; les seules zones grises du projet sont celles où on a regardé avant d'écrire.
12. **Passer un examen et gagner sa vie sont deux métiers** : passer = variance + règlement ; durer 6 mois = avantage. Les firmes vendent le premier, les réseaux montrent le premier, l'argent est dans le second.

---

## 7. Les challenges prop firm
### Ce que l'étude a établi (registre : ETUDE-PASSAGE-PROP)
| Chiffre | Valeur | Qualité de la source |
|---|---|---|
| Day traders gagnant de façon prévisible après coûts | **< 1 %** | **Audité** : étude académique Barber et al., Taïwan, 3,7 milliards de transactions, 1992-2006 |
| Perte moyenne d'un day trader | −23,9 points de base/jour (dont −7 en brut) | Audité (même étude) |
| Traders passant un challenge | ~14 % | Auto-déclaré : fournisseur FPFX via Finance Magnates, 300 000 comptes, non audité |
| Traders touchant au moins un paiement | ~7 % (paiement moyen ~4 % du compte) | Auto-déclaré (même source) |
| Firmes : passage par phase, survie des financés | Fourchettes 8-16 % selon firmes | Auto-déclaré par les firmes elles-mêmes ; **aucun taux audité par firme n'existe publiquement** |
| « Paiements vérifiés » des vendeurs de formation | Non vérifiables | Anecdotes commerciales, conflit d'intérêts direct |

### Passer sans avantage, gagner sans avantage : deux choses différentes
Calculs purs du projet (marches aléatoires simulées, coût 0,05R par
trade) : sans avantage, en misant gros, la probabilité de passer
atteint ~35 % par tentative sous le règlement le plus favorable —
mais la survie du compte financé à 6 mois tombe à 4-19 %, et
l'espérance par tentative est de **−282 à −509 $** pour un examen à
540 $. Avec un vrai petit avantage (+0,05R net par trade), tout
s'inverse : passage 75-96 %, survie 77-99 %.

**Coût par passage** = prix de l'examen ÷ probabilité de passage :
à 540 $ l'examen, cela fait **1 400 $ à 12 000 $** de frais cumulés
par passage selon le règlement et la mise (et 5 800 à 9 300 $ avec
l'avantage hors échantillon d'ORB-125). Le passage n'est que le
début : il faut ensuite survivre pour être payé (45 % des financés
touchent un premier paiement, selon la même source auto-déclarée).

### Ce que ça veut dire pour moi
Je n'ai, à ce jour, **aucun avantage démontré** (127 tests). Entrer
dans ce jeu maintenant, c'est acheter des billets de loterie à
espérance négative en espérant être dans les ~7 % payés — dont la
plupart le sont par variance, une fois. La seule porte d'entrée
rationnelle : prouver d'abord un avantage après coûts réels, sur
des données jamais vues, PUIS traiter le challenge comme une simple
formalité d'exécution.

### La firme visée (Hyper Growth, The5ers-type) : ce qui reste à vérifier sur la page OFFICIELLE
Relevé actuel (comparateurs, 2026-11, **à re-vérifier**) : cible
+10 %, perte journalière 3 % en « pause » (fermeture des trades,
reprise le lendemain — pas une élimination), drawdown maximal 6 %
statique, temps illimité. **À vérifier avant tout euro** : prix
exact et taille du compte ; part des profits reversée ; la perte
journalière se mesure-t-elle sur la balance à minuit ou sur le plus
bas de la journée en cours ? ; EA (robots) autorisés ou non ;
trading pendant les annonces économiques ; swap (coût de nuit)
réel du symbole ; délais et conditions de paiement. Aucune de ces
réponses ne se devine depuis la publicité, et la définition de la
perte journalière vaut à elle seule ±70 points de probabilité de
passage dans nos simulations.

---

## 8. Arbre de décision
| Chemin | Ce que ça coûte | Ce que ça peut rapporter | Délai réaliste | Critères d'arrêt écrits d'avance | Soutien des données |
|---|---|---|---|---|---|
| **A. S'arrêter ici** | 0 €, 0 heure | Évite les pertes des autres chemins ; le savoir produit reste acquis | Immédiat | — | Fort : c'est le seul chemin à espérance certaine (zéro perte) |
| **B. Compte personnel + tendance lente (démo d'abord)** | 3 mois de suivi léger ; ensuite, seulement si exécution fidèle, un petit compte dont le DD historique vaut −18 % | Moins que l'achat simple en gain (÷~4 sur 15 ans lus), mais des années 2022 à −6,5 % au lieu de −35,6 % | Démo 3 mois, puis décision | Démo : arrêt si DD >8 % ou financement réel débité incompatible avec les scénarios (voir fiche registre 769) | **Le mieux soutenu** : effet le plus stable du projet, même s'il reste « non concluant » |
| **C. Panel de marchés vierges (PANEL-C1)** | Jours-semaines de calcul, une seule lecture | Une réponse propre (positive ou négative) à la dernière vraie question | Semaines | Déjà écrits : <8 marchés valides = « insuffisant, on arrête » ; échec à l'étape recherche = arrêt définitif | Moyen : question propre, probabilité de survie estimée 25-40 % |
| **D. Challenge prop firm** | Prix de l'examen × tentatives (budget réaliste : 3-10 examens) + des mois | Un premier paiement seulement si avantage prouvé avant ; sinon espérance −282 à −509 $/tentative | 6-18 mois | N'entrer QUE si : coût réel mesuré ≤3 bp ET avantage hors échantillon >0 ET espérance par tentative >0 à la probabilité calculée | **Non soutenu aujourd'hui** : les 3 conditions sont non remplies (registre 767) |

**Le chemin que les données soutiennent le plus : B** (avec A comme
option parfaitement respectable). C est la seule recherche encore
propre. D est fermé jusqu'à nouvel ordre — pas par prudence vague,
mais par un critère écrit que les chiffres ne remplissent pas.

---

## 9. Risque en argent réel : ma copie actuelle du trader
Ce que les tests du projet disent de la mécanique copiée (grille
sans stop, telle que relevée chez le trader, lot copieur 0,19) :

| Fait mesuré dans le projet | Chiffre |
|---|---|
| Paniers fermés en gain (chez le copieur) | 190 sur 191 — et perte flottante vécue de **−2 277 $** pendant ce temps |
| La même mécanique rejouée hors échantillon (2026, avec sa structure) | **−63,9 %** du compte |
| La même mécanique avec de vrais stops | Espérance ≈ 0 (le « gain » était le risque caché) |
| Ce qui borne la perte d'une grille sans stop | **Rien**, sinon le margin call du broker : la perte maximale n'est pas un paramètre, c'est le compte |

Perte maximale selon le lot et le capital (scénario = le drawdown
flottant historique du projet, appliqué tel quel ; la perte réelle
d'une grille sans stop peut dépasser ces montants, jusqu'à la
totalité du compte — le tableau est un plancher de scénario, pas un
plafond) :

| Capital | Si le flottant atteint −20 % du compte | Scénario projet −63,9 % | Scénario extrême (sans stop : possible) |
|---|---|---|---|
| 500 $ | −100 $ | −320 $ | −500 $ (tout) |
| 1 000 $ | −200 $ | −639 $ | −1 000 $ (tout) |
| 5 000 $ | −1 000 $ | −3 195 $ | −5 000 $ (tout) |
| 10 000 $ | −2 000 $ | −6 390 $ | −10 000 $ (tout) |

À lot égal (0,19), la perte en dollars par point de prix est la même
quel que soit le capital : seul le pourcentage du compte change.
Réduire le lot divise la vitesse de perte, pas le mécanisme : sans
stop, une seule tendance longue de l'or contre les positions finit
par prendre ce que les 190 paniers gagnants ont accumulé — c'est
exactement ce que le hors-échantillon 2026 montre (−63,9 %).

---

## 10. Annexes
### Glossaire (français simple)
| Mot | Ce que c'est |
|---|---|
| R | Le gain ou la perte d'un trade, exprimé en multiples du risque pris. −1R = « j'ai perdu ce que j'avais accepté de perdre » |
| Drawdown (DD) | La plus grosse baisse depuis un sommet du compte. −38 % de DD = le compte est descendu de 38 % sous son plus haut |
| PF (profit factor) | Somme des gains ÷ somme des pertes. 1,15 = on gagne 1,15 pour 1 perdu (avant de savoir si c'est du hasard) |
| bp (point de base) | 0,01 %. Un coût de 2 bp sur 10 000 $ = 2 $ |
| Sharpe | Le gain moyen divisé par son irrégularité. Plus c'est haut et stable, mieux c'est ; sous ~0,5, c'est médiocre |
| Percentile du hasard | On mélange les résultats au hasard 1 000 fois : si le vrai résultat est au 46e percentile, le hasard fait aussi bien 54 % du temps |
| Hors échantillon | Des données que la règle n'a jamais vues pendant sa conception. La seule preuve qui compte |
| Espérance | Le gain moyen par trade ou par tentative, en tenant compte des probabilités |
| Volatilité réalisée | À quel point le prix a bougé récemment (ici sur 20 jours) |
| Swap / financement | Ce que le broker facture (ou paie) pour garder une position la nuit |
| Segment scellé | Des données mises de côté sans jamais les lire, réservées à un seul test futur |
| Compteur de tests | Le nombre total d'essais du projet (127) : plus il monte, plus un « bon » résultat a de chances d'être un faux positif |

### Fichiers et commits principaux
| Quoi | Où |
|---|---|
| Registre complet (769 entrées, chaîne vérifiable) | `reports/meta_alpha/TRIAL_LEDGER_CHAIN.json` ; vérification : `ci_tools/ledger_chain.py` (`verify()`) |
| Rapport final précédent (parties A-E) | `docs/checkpoints/RAPPORT_FINAL_PROJET_2026.md` (registre 761) |
| Clôture ORB-125 + archives (EA, protocoles, journaux) | `docs/checkpoints/PROGRAMME_EDGE/ARCHIVE/CLOTURE_ORB125.md` et `ARCHIVE/FORWARD_ORB125/` (registre 767) |
| EA MQL5 compilé (0 erreur) | `ARCHIVE/FORWARD_ORB125/EA_FINAL/ORB125_EA_v2.mq5` (+ README, références robot) |
| Étude challenges prop firm | `docs/checkpoints/ETUDE_PROP_PASSAGE/RAPPORT.md`, calculs `ci_tools/etude_passage_monte.py` (registre 762) |
| Fiche tendance lente | `docs/checkpoints/TENDANCE_LENTE/FICHE.md` + `SPEC.md` + `resultats.json` (registre 768-769) |
| PANEL-C1 préenregistré (non lancé) | `docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/SPEC_PANEL_C1.json`, amendement 1, `RAPPORT_QUALITE.md` (registre 758-760) |
| Outil edge_finder | `ci_tools/edge_finder/` (architecture, auto-validation, plan : registre 755-757) |
| Bilans de phases | `docs/checkpoints/PROGRAMME_EDGE/PHASE1_BILAN.md`, `PHASE2_HYPOTHESES.md` (registre 753-754) |
| Données | `docs/checkpoints/PROGRAMME_EDGE/` (USTECH 1 min et D1, or, indices ; 685 M de ticks certifiés pour le corpus historique) |

### Comment tout reproduire
1. `git clone` du dépôt, branche `arena/afe12737-xauusd-quant-research`.
2. Vérifier le registre : `python3 -c "import sys; sys.path.insert(0,'ci_tools'); from ledger_chain import verify; print(verify())"` → doit afficher 769 entrées, chaîne valide.
3. Chaque campagne a son script dans `ci_tools/` (ex. `orb125_run.py`) et ses résultats JSON/CSV à côté de son rapport : relancer le script recalcule le même résultat sur les mêmes données (environnement : Python, pandas, numpy, scipy).
4. Les collectes de données passent par GitHub Actions (le téléchargement direct Dukascopy est impossible depuis l'environnement du projet) : workflows `.github/workflows/`, déclencheurs `import_trigger/`.
5. L'EA se compile dans MetaEditor (F7) : ouvrir `ORB125_EA_v2.mq5`, Compiler → 0 erreur attendue.

---
*Fin du rapport. Registre : 769 entrées. Aucun modèle validé, aucun
avantage démontré, aucun argent réel engagé dans les tests. Les
trois phrases à retenir : le coût réel décide des petits effets ;
la perte journalière décide des challenges ; et seul un avantage
prouvé sur des données jamais vues justifierait de remettre un euro
sur la table.*
