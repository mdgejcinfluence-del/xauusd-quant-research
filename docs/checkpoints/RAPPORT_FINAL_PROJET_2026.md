# RAPPORT FINAL DU PROJET — META ALPHA (XAUUSD / indices / prop firm)
Français simple, chiffres des rapports. Aucun nouveau test dans ce
document. Registre : 760 entrées, chaîne valide. Compteur :
**127 tests de stratégies + l'outil edge_finder**. Aucun modèle
VALIDATED. `profitable_edge=False` du début à la fin. Démo uniquement.

# PARTIE A — TOUT CE QUI A ÉTÉ TESTÉ
| Campagne | Question posée | Données (marché, période, volume) | Règle | Résultat après coûts | vs hasard | Verdict | Ce qu'on a appris | Temps estimé |
|---|---|---|---|---|---|---|---|---|
| Copy trading / grid (TRADER_003) | Peut-on dater et reproduire les entrées d'un trader copié gagnant ? | XAUUSD, relevé copieur 397 trades, ticks du corpus | Grille + paniers sans stop (mécanique relevée) | Copieur réel +8 125 $ ; flottant vécu −2 277 $ ; datation des entrées AUC ≤0,80 | hasard 46e pct | NON identifiable | Les gains viennent de la structure (tenir les pertes), pas du timing ; risque de queue caché | ~4 semaines |
| Risque défini XAUUSD (RISQUE-DEFINI-V1, ALGO V1) | La même mécanique avec stops réels gagne-t-elle ? | XAUUSD tick 2010-2026, 685 M ticks, 348 partitions | Entrées du copieur + stop/objectif définis | Espérance ≈ 0 ; hors-échantillon 2026 : négatif 8 mois/8 (GRID flottant −63,9 %) | ≈ hasard | REJETÉ | Dès qu'un stop réel existe, l'avantage disparaît | ~3 semaines |
| MA-058→071 (microstructure, bid/ask, régimes) | Un signal tick/M1 prédit-il la suite ? | XAUUSD tick et M1 | ~30 familles : impulsions, contraction, asymétries, séquences, horaires | MA-064 +89 PF 1,81 mais DD −46 ; MA-071 AUC 0,549 | ≤ hasard | REJETÉS / scellés | À 1 min, le bruit + les coûts dépassent tout signal testé | ~8 semaines |
| Fade USTECH | Le retournement après auction ratée paie-t-il ? | USTECH 1 min, 2022-2026, 56 mois | Fade figé | **0 signal généré** | n/a | REJETÉ | La configuration n'existe pas dans ces données | ~1 semaine |
| R1/R2/R3 (USTECH-R123) | 3 règles intrajournalières figées survivent-elles au segment test lu une fois ? | USTECH 1 min 2022-2026 | R1 cassure de range filtrée EMA50, cible 1,5R ; R2 RSI2/VWAP ; R3 fin de séance | R1 test **−0,094R** ; survie seulement si coût ≤3,4 bp | < seuil corrigé | REJETÉS | L'intraday 1 min meurt par les coûts avant le hasard | ~2 semaines |
| Calendrier C1/C2/C3 (CAL-110/111/112) | Des effets de calendrier (jour/heure) existent-ils ? | USTECH 1 min 2022-2026 | 3 règles figées | C1 −0,229R, C2 −0,424R, C3 −0,322R | négatif | REJETÉS | Aucun effet calendrier exploitable après coûts | ~1 semaine |
| MA200 (TREND-113, PROPFIRM-114) | La tendance lente bat-elle le buy & hold, et passe-t-elle un challenge ? | USTECH D1 2012-2026 | Long si clôture > MA200, sinon plat ; puis vol cible pour challenge | Test : **+70,2 %, DD −10,4 %** vs B&H +57,0 %, DD −37,4 % ; challenge simulé : P=20-22 % (critère 40 %) | hasard challenge 18,9 % | REJETÉE (stabilité MA250 ; challenge trop lent) | La seule règle qui bat le B&H en rendement/DD — mais pas en Sharpe requis pour un challenge | ~9 semaines (collecte D1) |
| Portefeuille multi-marchés (115/116/117) | Diversifier 4 marchés sauve-t-il le challenge ? | USTECH, US500, DAX, USDJPY D1 2012-2026 | Tendance + vol cible, levier ≤3× | P max **12,7 %** ; B&H équipondéré 14,4 % au-dessus ; échecs « jour » 71 % | ≈ hasard | REJETÉ | Les indices sont corrélés à 0,7-0,9 : la diversification est illusoire en crise ; Sharpe 0,61 vs 2,17 requis | ~2 semaines |
| AB-118 (A=MA200, B=RSI2 en tendance) | La réversion courte en tendance a-t-elle un edge ? | 4 marchés D1, dev/val/test lu une fois | RSI2<10 et prix>MA200, sortie courte | B : **+0,088R, PF 1,51**, positif sur 3 segments ; mais 2018 −0,18R, 2022 −0,45R | hasard 80,9e pct (< p90 exigé) ; p≈0,040 | REJETÉ (conditionné, A+B non validé) | Le signal d'entrée le plus réel du projet — trop petit et trop dépendant du régime pour être prouvé | ~2 semaines |
| PROPFIRM-114 & LIBRE-119/120 (simulateurs de challenge) | Dimensionner pour la cible fait-il passer ? | Mêmes données, fenêtres de challenge simulées | Vol cible / levier 2,5×, cibles 10 % en 63-126 j | P(passage) 10-22 % ; **échecs par la perte journalière : 61-82 %** | hasard 18,9 %, bootstrap 14 % | REJETÉS | La perte journalière intrajournalière est LA contrainte ; le DD total ne tue presque jamais | ~3 semaines |
| CLASSIQUES-121/122/123 | Les stratégies publiées (Moskowitz, Antonacci, Gatev) marchent-elles ici ? | 4 marchés D1 2012-2026 | Paramètres d'origine, aucun réglage | TSMOM −8,4 % (Sharpe −0,05) ; dual momentum +43,9 % Sharpe 0,25 (B&H 0,69) ; paires −32,9 % | p = 0,41 ; t=−2,15 | REJETÉS | Sur 4 marchés corrélés en CFD, les classiques ne battent pas le B&H ; le spread de paires n'est pas stationnaire | ~1 semaine |
| OVERNIGHT-124 | La prime nocturne des indices est-elle exploitable ? | USTECH 1 min 2022-2026, 1 485 nuits | Long clôture RTH → ouverture suivante | Brut **+5,68 bp/nuit**, Sharpe 1,09 ; à 5 bp de coût : +0,68 bp, p=0,376 ; B&H même période inférieur en Sharpe | p brut 0,0042 (seuil 0,0004) | REJETÉ | Effet réel en brut, de la taille exacte du coût inconnu ; 46,9 % de nuits positives | ~1 semaine |
| ORB-125 (+ CHALLENGE-127, VERIF-127) | Une cassure d'ouverture conçue « perte journalière d'abord » passe-t-elle un challenge ? | USTECH 1 min 2022-2026, 1 045 trades | Range 9h30-9h59, entrée 1re clôture au-delà après 10h, stop opposé, sortie 15h59, 1/jour, risque 0,5 % | Edge : +0,074R à 2 bp, PF 1,15, **p=0,035** → rejeté comme edge. Challenge simulé (The5ers-type) : **88,8 % de passages, médiane 7,5 mois** ; hasard conditionné : 21 % ; à 5 bp : 54,9 %, à 6 bp : 10,9 % | p=0,035 (seuil 0,0004) | REJETÉ comme edge ; CANDIDAT challenge non prouvé | Le dimensionnement (pire jour −1,13 %) neutralise la perte journalière ; il faut ~1 960 trades pour prouver +0,074R | ~2 semaines |
| FIBO-126 (stratégie Deleuze) | La stratégie Fibonacci 38,2 or M45 bat-elle l'or détenu ? | XAUUSD M1 bid/ask, 34 mois 2021-2026, 194 trades | Achat sur retracement 38,2 en tendance, objectif 3R, spread réel payé | +0,139R, PF 1,21, compte +13,7 % ; **buy & hold or : +88,3 %** sur les mêmes segments | p=0,130 | REJETÉ | Positive mais 6× moins que détenir le métal : le bêta fait le travail | ~1 semaine |
| edge_finder + auto-validation (Phase 1-3) | Peut-on industrialiser la recherche sans faux positifs ? | Synthétique + rejeu des verdicts connus | Outil 6 modules, bibliothèque fermée de 7 signaux, compteur hérité 127 | Faux positifs **0 %** (IC95 ≤0,38 %, 1 000 répétitions) ; piège futur détecté ; puissance : fiable seulement ≥+0,2R avec ~20 ans de trades ; MA200 rejugée « non concluant » | n/a | UTILISABLE AVEC LIMITES | L'outil est spécifique mais peu puissant : le compteur de 127 tests est un handicap permanent | ~1 semaine |
| PANEL-C1 (préenregistré, NON exécuté) | La tendance TSMOM252 a-t-elle un rendement de panel positif sur marchés vierges ? | 10 candidats vierges (FX, indices, argent), qualité sondée | Schéma C hiérarchique, alpha 0,000390625, pondération inverse-vol 60 j | **Aucun résultat : arrêté au rapport qualité** (FX et argent : 12/12 mois aux années témoins 2007-2022 ; indices pleins dès 2012) | faux positifs du schéma re-mesurés : 0 % | EN ATTENTE de décision | La seule question neuve encore posable proprement | ~1 semaine (qualité) |

# PARTIE B — ÉTABLI / NON ÉTABLI / IMPOSSIBLE À SAVOIR
| Fait | État | Confiance | Chiffres |
|---|---|---|---|
| La perte journalière intrajournalière est la contrainte n°1 en challenge | ÉTABLI | Haute (5 campagnes + données firmes) | 61-82 % d'échecs « jour » chez nous ; 71-79 % chez les firmes (300 k comptes) |
| Aucun signal intraday 1 min testé ne survit à ≥3 bp de coût | ÉTABLI | Haute | R1 survie ≤3,4 bp ; C1-C3 −0,23 à −0,42R ; fade 0 signal |
| Le buy & hold n'est battu par aucune règle testée (sauf MA200 en rendement/DD) | ÉTABLI | Haute | Or +88,3 % vs FIBO +13,7 % ; indices B&H Sharpe 0,69 vs dual 0,25 |
| Dimensionner à ≤0,5 % de risque réel/jour rend la perte journalière non contraignante | ÉTABLI | Haute | Pire jour ORB-125 : −1,13 % ; passages simulés 88,8 % |
| Des effets bruts petits existent (nocturne, ORB, RSI2-tendance) | ÉTABLI (en brut) | Moyenne | +5,68 bp/nuit ; +0,116R brut ; +0,088R |
| Ces effets ont une espérance nette > 0 | NON établi | — | p = 0,376 / 0,035 / 0,040 contre seuils ≤0,0004 après correction |
| Un effet persiste hors échantillon / après 2026 | NON établi | — | A/B a échoué en 2018 et 2022 ; 2026 déjà négative pour ORB (−4,5R) |
| Le coût réel HFM rend ORB/nocturne rentables ou non | NON établi | — | Seuils de survie : ORB ~5 bp, nocturne 5,68 bp/nuit ; coût réel jamais mesuré |
| Une firme donnée paiera durablement | IMPOSSIBLE avec des prix seuls | — | Plaintes documentées : refus au 1er gros payout, règles rétroactives (étude firmes) |
| L'effet des annonces, du carnet, des swaps réels | IMPOSSIBLE avec des prix seuls | — | Pas de calendrier, pas de carnet, pas d'export broker |
| Le timing du trader copié | IMPOSSIBLE (prouvé négativement) | Haute | AUC ≤0,80, hasard 46e pct sur 397 trades |

Seuils quantifiés (rappel) :
| Seuil | Valeur |
|---|---|
| Coût maximal de survie | R1 ≈3,4 bp ; ORB-125 ≈5 bp (6 bp → passages 10,9 %) ; nocturne 5,68 bp/nuit |
| Sharpe requis vs réalisé (challenge rapide) | 2,17 requis (+15 %/63 j) vs 0,61 réalisé (portefeuille) ; écart ×3,5 |
| Décomposition des 88,8 % d'ORB-125 | ~21 points : structure (temps illimité, barrières) ; ~23 : trajectoire 2022-2026 ; ~45 : espérance mesurée (non significative) |
| P(passage) SANS avantage selon le règlement | Pause journalière + DD statique (Hyper Growth) : hasard 21 % (2 bp), 13,5 % (3 bp), 9,2 % (4 bp) ; terminaison journalière −4 % intrajournalière avec dimensionnement « pour la cible » : ~14-19 %, morts par le jour 61-82 % ; DD trailing vs statique : −1 à −2 points seulement |
| Puissance | Prouver +0,074R demande ~1 960 trades ; +0,1R en panel RSI2 (30 marchés) devient détectable (MDE 0,05-0,06R) |

# PARTIE C — PISTES À NE PAS OUVRIR
| Piste fermée | Pourquoi c'est sans espoir ici | Preuve chiffrée | Temps économisé |
|---|---|---|---|
| Chercher une stratégie pour valider un challenge RAPIDEMENT avec des prix seuls | La vitesse exige du levier ; le levier rapproche le pire jour de la limite −4/5 % ; la mort précède la cible | À risque « pour la cible » : 61-82 % d'échecs par le jour ; P(passage) 10-22 % ≈ hasard 14-19 % ; le seul design survivant (ORB) passe en médiane 7,5 MOIS | Des mois de tentatives par firme |
| Intraday 1 minute (nouveaux signaux sur indices/or) | L'effet brut des meilleurs signaux ≈ le coût d'un aller-retour ; le spread mange tout | Survie ≤3,4 bp (R1) ; C1-C3 −0,23 à −0,42R ; 30+ familles MA rejetées ; 1 min = là où le coût relatif est maximal | 6-12 mois |
| Grids / martingales sans stop | Le gain est une prime d'assurance vendue : petits gains répétés contre une perte rare et totale ; en prop firm, un seul jour tue le compte | Copieur : 190/191 paniers gagnants mais flottant −2 277 $ réel et −63,9 % hors-échantillon ; RISQUE-DEFINI (avec stops) = espérance 0 | Le prix de plusieurs comptes |
| Reverse engineering du timing d'un trader | L'information n'est pas dans les prix d'entrée : prouvé sur 397 trades réels | AUC ≤0,80 toutes méthodes, hasard au 46e percentile ; les gains venaient de la structure, pas des entrées | 4+ semaines déjà dépensées, à ne pas refaire |
| Petits effets (< 2× le coût plausible) | Même réels, ils sont indiscernables du hasard avec nos volumes et inversés par 1-2 bp d'erreur de coût | Nocturne : +5,68 bp brut, 0 à 5 bp de coût ; ORB : +0,074R, p=0,035 (il faudrait 1 960 trades) ; FIBO : positif mais 6× sous le B&H | Des années de forward illusoire |
| Nouvelle recherche sur des données déjà lues (USTECH 1 min/D1, or, USDJPY) | Tout y a été regardé par ≥8 campagnes ou des études descriptives ; un « nouvel » effet y serait de la relecture déguisée | Compteur à 127 ; seuils Bonferroni à 0,0004 ; la famille ORB elle-même a été choisie après avoir vu les résultats voisins (déclaré) | Tout le budget futur |
| Optimisation de paramètres sur nos données (changer 252→200 j, range 30→45 min, RSI 10→5…) | Chaque variante consomme du compteur et sélectionne le bruit ; le projet l'a vérifié à chaque fois (MA150/250, RSI<5 : −0,001R) | RSI<5 −0,001R contre +0,088R à <10 ; MA250 a fait rejeter TREND-113 ; top-5/100 de Deleuze = même biais | Le temps de « presque » indéfiniment renouvelé |
| Suivre les stratégies de vendeurs/YouTube sans track record tiers | 56 % des finfluenceurs étudiés sont anti-compétents ; les « meilleures » stratégies publiques testées chez nous ne battent pas le B&H | FIBO-126 : +13,7 % vs +88,3 % ; étude : 28 % compétents seulement ; « 1 M€ de payouts » auto-déclaré non vérifié | Le prix des formations |
| Le segment scellé EDGE brûlé pour une petite hypothèse | 11 mois ≈ effet détectable 0,24R, très au-dessus des effets attendus ~0,1R ; usage unique | Virginité déjà entamée (seul EURUSD propre) ; le brûler = résultat non concluant garanti + perte de la seule fenêtre vierge préenregistrée | La seule réserve stratégique du projet |

# PARTIE D — PISTES ENCORE OUVERTES, CLASSÉES
| Rang | Piste | État exact | Coût en temps | Probabilité de succès honnête | Au mieux, elle apporte |
|---|---|---|---|---|---|
| 1 | **PANEL-C1** : tendance TSMOM252 sur 10 marchés vierges (préenregistré, registre 758-759) | Qualité faite ; test principal NON lancé ; min 8 marchés ≥15 ans requis | Collecte D1 complète : jours à semaines de CI ; lecture unique ensuite | Détection si l'effet panel ≥ Sharpe ~0,55 : la littérature donne ~0,4 au trend diversifié → **probabilité de SURVIT estimée 25-40 %** ; probabilité que ce soit un vrai edge utilisable ensuite : plus basse | La première réponse propre à « la tendance marche-t-elle hors de nos 4 marchés lus ? » — positive ou négative, elle clôt la question |
| 2 | **Coût réel MT5** (export spread/swap USTECH + XAUUSD) | En attente de l'utilisateur depuis le début | 1 heure d'export, 1 session de recalcul préenregistré | Ne « réussit » pas : il tranche. Si spread A/R ≤3 bp, ORB/nocturne redeviennent discutables ; si ≥5 bp, ils sont morts sans appel | Transforme 3 ans d'incertitude en un nombre ; débloque ou ferme les pistes 1 et 3 |
| 3 | **Forward démo ORB-125** (8 semaines, protocole + EA fournis) | Protocole, journal et EA livrés ; jamais démarré | 8 semaines d'exécution démo (2 rendez-vous/jour ou EA) | Teste l'exécution, pas l'avantage : succès = coût réel ≤3 bp et écarts ≤0,15R ; probabilité inconnue tant que le coût est inconnu (c'est le but) | Le premier chiffre de coût réel du projet, et un candidat challenge documenté ou abandonné proprement |
| 4 | **Règles officielles de la firme visée** (perte jour : clôture vs intrajournalier ; swap ; EA autorisé) | Jamais lues sur source officielle pour une firme choisie | 1 session de lecture | Déterminant : nos simulations montrent ±70 points de P(passage) selon ce seul paramètre | Choisir la firme sur ses règles réelles plutôt que sur sa publicité |
| 5 | **Segment scellé EDGE** (décision d'usage unique) | Scellé ; EURUSD seul encore propre | Une lecture, une fois, quand une hypothèse ≥0,24R d'effet attendu existera | Faible en l'état : aucune hypothèse actuelle n'atteint l'effet détectable | Une réserve pour le jour où une vraie grosse hypothèse apparaît |
| 6 | **Buy & hold comme référence** (or / indices) | Retenu officiellement (registre 748), non validé comme edge | Suivi démo si souhaité | Ce n'est pas une piste de recherche : c'est l'étalon (+88,3 % or sur segments lus ; DD −26,5 %) | Le benchmark que toute future prétention devra battre, nette de coûts |

# PARTIE E — CE QUI MANQUE
| Donnée / mesure manquante | État | Ce qu'elle débloque |
|---|---|---|
| Export MT5 spread + commission par symbole (USTECH, XAUUSD), aux heures de trading | Jamais reçu (demandé depuis PROPFIRM-114) | Le seuil de survie réel d'ORB-125 et du nocturne ; le filtre 2× cesse d'être une fourchette |
| Swap long/short réels par marché (prop firm visée) | Jamais reçu | Le coût de détention du panel PANEL-C1 et de toute position overnight ; sans lui, conclusions « conditionnelles au swap » |
| Prix du challenge, taille de compte, partage des profits | Jamais fournis (paramètres laissés ouverts par décision) | Le calcul économique EV = P×(partage×profit) − prix, en scénarios hasard/backtest/prudent |
| Définition exacte de la perte journalière de la firme (balance de clôture vs plus bas intrajournalier d'équité) | Non lue sur source officielle | Le choix de la firme et le dimensionnement : c'est LE paramètre qui vaut ±70 points de probabilité de passage |
| Historique D1 long des marchés vierges (panel) | Qualité sondée seulement (années témoins) | Le test PANEL-C1 lui-même : inventaire mois par mois, découpe 60/20/20, lecture unique |
| Calendrier des annonces éco / heures de roll | Absent | Toute règle sensible aux annonces ; l'exclusion news des protocoles |
| Volume réel / carnet d'ordres | Absent des CFD | Les signaux de microstructure — définitivement hors de portée avec des prix seuls |

## Conclusion du projet (sans embellissement)
127 stratégies testées avec préenregistrement, correction de
multiplicité et coûts : **aucune n'a démontré un avantage**. Ce qui
a été démontré, c'est pourquoi : les effets réels sont de la taille
des coûts inconnus, la contrainte qui tue est journalière et
intrajournalière, et le marché lui-même (buy & hold) bat presque
toutes les règles. Il reste une question neuve proprement posée
(PANEL-C1), deux mesures à prendre (coût réel, règles de firme) et
un étalon (buy & hold). Tout le reste est fermé, preuves à l'appui.
— Fin du rapport. Registre : 760 entrées. Aucun argent réel n'a été
engagé à aucun moment du projet.
