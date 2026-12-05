# COMMENT DES TRADERS PASSENT DES CHALLENGES PROP FIRM — ÉTUDE (pas une recherche d'edge)
Français simple. Aucune règle de trading ajustée à nos données,
aucun test de marché. Seules sources externes classées + calculs
mathématiques purs (marches aléatoires simulées, code :
`ci_tools/etude_passage_monte.py`, résultats :
`monte_resultats.json` et `monte_resultats_seuils.json`).
Registre projet : 761 entrées au départ de l'étude. Démo uniquement.

# 1. SOURCES — classées par qualité
Légende : **AUDITÉ** = données brutes ou étude indépendante vérifiable ;
**AUTO-DÉCLARÉ** = publié par une firme/fournisseur, non audité ;
**ANECDOTE** = récit individuel non vérifiable.

| Chiffre | Valeur | Source | Classe | Limite |
|---|---|---|---|---|
| Traders passant un challenge | ~14 % | FPFX Tech via Finance Magnates : 300 000 comptes, ~100 000 traders, 10 firmes | AUTO-DÉCLARÉ (fournisseur tech, échantillon non audité) | Mélange comptes et traders ; définitions non standardisées |
| Traders recevant au moins un payout | ~7 % de tous les traders (≈45 % des financés) | Même étude FPFX | AUTO-DÉCLARÉ | Ne dit rien des 2e/3e payouts ni de la durée de vie |
| Payout moyen | ~4 % de la taille du compte (~4 000 $ sur 100 k$) | Même étude FPFX | AUTO-DÉCLARÉ | Moyenne sur les seuls payés |
| Dépense moyenne par trader | ~800 $ sur ~3 challenges ; 2,2 firmes par trader | Même étude FPFX | AUTO-DÉCLARÉ | Contredit par PipFarm (sondage 450 pers.) : 4 200 $, 41 % « rentables » — sondage biaisé |
| Topstep 2025 : combines → financé | 16,8 % des combines ; 33,3 % des financés payés ; 0,71 % promus « live » | Divulgation Topstep 2025 | AUTO-DÉCLARÉ (firme, futures uniquement) | Une firme, un produit |
| FTMO : passage Phase 1 | 8-10 % (déclaration du CEO) | Interviews FTMO | AUTO-DÉCLARÉ | Aucune donnée brute |
| Day traders gagnant de façon prévisible après coûts | **< 1 %** (~4 000 sur ~450 000/an) | Barber, Suk-Yee, Odéan, Zhang, Taïwan 1992-2006, 3,7 milliards de transactions | **AUDITÉ** (revue académique, données d'échange complètes) | Actions taïwanaises ; mais c'est la seule mesure exhaustive existante |
| Perte moyenne du day trader | −23,9 points de base/jour nets ; −7 pb bruts | Barber et al. 2020 (même corpus) | **AUDITÉ** | Les coûts aggravent ~3× une perte déjà présente en brut |
| Survie des day traders | 44 % à 1 an, 24 % à 2 ans, 15 % à 3 ans | Barber et al. 2020 | **AUDITÉ** | Concerne la persistance d'activité |
| Part des finfluenceurs « anti-compétents » | 56 % (−2,3 %/mois pour les suiveurs) | Swiss Finance Institute | **AUDITÉ** (étude académique) | Réseaux sociaux, pas prop firm |
| Part de financés recevant un payout | Fourchettes publiées : 20-45 % selon firme/source | Compilations secondaires (PropFundHub, forums, rapports de firmes) | AUTO-DÉCLARÉ à ANECDOTE | **Non vérifiable** proprement ; aucun registre public |
| Durée de vie d'un compte financé | « 3-6 mois », « 25-35 % actifs à 6 mois » | Compilations secondaires citant des tableaux de bord de firmes | AUTO-DÉCLARÉ | Aucune source primaire accessible |
| Interviews de traders financés (risque 0,25-1 %, 1-2 instruments) | Profil récurrent | Interviews FTMO | ANECDOTE sélectionnée (la firme choisit qui elle interviewe) | Biais de survie maximal |
| « Payouts vérifiés » de vendeurs de formation (ex. « Top 2 FTMO ») | Auto-proclamés | Sites commerciaux partenaires | ANECDOTE commerciale | **Non vérifiable**, conflit d'intérêts direct |

**Ce qui n'est pas vérifiable aujourd'hui** : aucun taux de passage
audité par firme et par règlement ; aucune distribution publique des
payouts répétés ; aucune durée de vie de compte financé issue de
données brutes ; aucun track record de vendeur audité par un tiers
indépendant. Tout chiffre « par firme » vient de la firme elle-même.

# 2. MÉCANISMES — comment un passage peut se produire
| Mécanisme | Explication | Chiffres connus | Ce qui manque |
|---|---|---|---|
| Variance pure (miser assez gros, attendre un bon tirage) | Sans avantage, la probabilité d'atteindre +10 % avant −6 % est une probabilité de ruine de marche aléatoire : elle monte avec la taille de mise | Nos calculs §3 : 21-35 % par tentative (Hyper Growth) selon la mise ; observé toutes firmes : 14 % (FPFX, auto-déclaré) | La part réelle des passeurs qui n'avaient aucun avantage (inobservable directement) |
| Structure du règlement | Pause journalière ≠ terminaison ; DD statique ≠ trailing ; temps illimité : la même performance donne des probabilités très différentes | Nos calculs §3 : à mise et avantage égaux, FTMO 2 étapes ≈ 2-3× plus dur que Hyper Growth ; la terminaison journalière tue 65-93 % des chemins à mise ≥1 % | Les règlements changent ; définitions exactes (clôture vs intrajournalier) souvent floues publiquement |
| Tentatives répétées | P(au moins un passage en n essais) = 1−(1−p)ⁿ : à p=15 %, 3 essais → 39 % | FPFX : ~3 challenges par trader en moyenne, ~800 $ dépensés | L'indépendance entre essais (le trader change… ou pas) |
| Avantage réel d'une minorité | Une petite fraction a une espérance positive nette et passe presque sûrement à petit risque | Académique : <1 % des day traders gagnent de façon prévisible (audité) ; nos calculs : à +0,05R net/trade et 0,25-0,5 % de risque, P(passage) = 75-96 % | Identifier ces traders AVANT (impossible sur un récit ou un payout unique) |
| Biais de survie | On ne voit que les passeurs : interviews, captures, classements. Les ~86-93 % d'échecs sont invisibles | 7 % payés (FPFX) contre 100 % des témoignages publics qui sont des réussites | Le dénominateur de chaque témoignage (combien d'essais, combien de comptes brûlés avant) |
| Apprentissage des règles (pas du marché) | Les 2e/3e tentatives réussiraient mieux : on apprend le règlement, pas un edge | Compilations secondaires : taux doublé aux tentatives 2-3 (auto-déclaré, non vérifiable) | Données brutes par numéro de tentative |

Ces mécanismes ne s'excluent pas : le même passeur peut cumuler
variance favorable, règlement favorable, 3e tentative et petit
avantage. Les données publiques ne permettent pas de répartir les
passages entre ces causes — c'est une limite, pas un détail.

# 3. MATHÉMATIQUES PURES (aucune donnée de marché)
**Modèle déclaré** : trades indépendants, gain +1R ou perte −1R,
coût 0,05R par trade déduit (le « sans avantage » a donc une
espérance nette de −0,05R/trade : battre le hasard en brut ne suffit
pas, il faut battre le coût). 3 trades/jour, maximum 3 000 trades,
6 000 chemins simulés par case, graine fixée 20261205. Compte de
référence 100 000, prix d'une tentative 540 (ordre de grandeur FTMO
100k ; le prix exact Hyper Growth varie — les formules sont données
pour recalculer). Partage des profits supposé 80 %. Payout modélisé :
un retrait au bout de 6 mois du profit positif si le compte financé
est encore vivant (pas de seuil minimal, pas d'impôt, pas de frais —
hypothèses favorables signalées).

Règlements simulés : **Hyper Growth** (cible +10 %, DD statique −6 %,
pause journalière −3 % qui arrête la journée sans éliminer, temps
illimité) ; **Variante terminaison** (identique mais −3 % dans la
journée = compte fermé) ; **FTMO** (2 étapes +10 %/+5 %, DD statique
−10 %, perte journalière −5 % éliminatoire).

## 3.1 Probabilité de passage selon la mise (espérance nette par trade)
| Règlement | Mise/trade | −0,05R (sans avantage, coûts payés) | 0,00R (coûts exactement couverts) | +0,05R | +0,10R |
|---|---|---|---|---|---|
| Hyper Growth | 0,25 % | 1,5 % | 36,3 % | 91,8 % | 99,5 % |
| Hyper Growth | 0,5 % | 9,4 % | 37,8 % | 74,8 % | 92,4 % |
| Hyper Growth | 1 % | 21,1 % | 37,4 % | 58,9 % | 74,8 % |
| Hyper Growth | 2 % | 28,6 % | 38,2 % | 47,8 % | 59,9 % |
| Hyper Growth | 5 % | 34,9 % | 40,0 % | 45,6 % | 50,4 % |
| Terminaison jour | 0,5 % | 10,1 % | 40,1 % | 73,6 % | 91,7 % |
| Terminaison jour | 1 % | 7,0 % (dont 89 % morts par le jour) | 12,9 % | 20,9 % | 30,5 % |
| Terminaison jour | 2 % | 14,6 % (79 % morts par le jour) | 20,4 % | 24,5 % | 32,1 % |
| FTMO 2 étapes | 0,5 % | 4,5 % | 32,8 % | 80,2 % | 96,7 % |
| FTMO 2 étapes | 1 % | 12,7 % | 32,9 % | 60,0 % | 80,9 % |
| FTMO 2 étapes | 2 % | 12,1 % (78 % morts par le jour) | 19,9 % | 28,9 % | 39,1 % |
| FTMO 2 étapes | 5 % | 6,5 % (94 % morts par le jour) | 9,1 % | 9,4 % | 12,8 % |

Lectures : (a) sans avantage, miser plus gros augmente P(passage)
jusqu'à un plafond (la barrière de perte se rapproche aussi) ;
(b) avec un vrai avantage, c'est l'inverse : la petite mise gagne
presque sûrement, le temps illimité fait le travail ; (c) à 0,00R
net, P(passage) ≈ 33-40 % partout : c'est la valeur « pile ou face
honnête » de ces barrières (formule de ruine : 6/(6+10) = 37,5 %
pour Hyper Growth) ; (d) la terminaison journalière à mise ≥1 % tue
par le jour avant toute autre chose — conforme à nos 5 campagnes et
aux causes d'échec publiées (71-79 %).

## 3.2 Coût par passage, survie du compte financé, espérance
| Cas (mise 1 % sauf mention) | P(passage) | Coût moyen par passage (540/P) | Survie du financé à 6 mois | Payout espéré par compte financé (modèle) | EV par tentative = P×payout − 540 |
|---|---|---|---|---|---|
| Hyper Growth, −0,05R | 21,1 % | 2 562 | 8,1 % | 782 | **−375** |
| Hyper Growth, −0,05R, mise 2 % | 28,6 % | 1 890 | 3,8 % | 902 | **−282** |
| Hyper Growth, −0,02R, mise 2 % | 34,6 % | 1 563 | 9,1 % | 2 633 | +370 |
| Hyper Growth, 0,00R, mise 1 % | 37,4 % | 1 443 | 25,2 % | 3 601 | +808 |
| Hyper Growth, +0,05R, mise 0,5 % | 74,8 % | 722 | 76,6 % | 7 699 | +5 217 |
| FTMO, −0,05R | 12,7 % | 4 262 | 14,6 % | 1 111 | **−399** |
| FTMO, 0,00R, mise 1 % | 32,9 % | 1 643 | 39,8 % | 4 894 | +1 069 |
| FTMO, +0,05R, mise 0,5 % | 80,2 % | 674 | 91,7 % | 8 226 | +6 054 |

**Avertissement sur ces EV positives à 0,00R** : elles viennent de
l'asymétrie du contrat (perte plafonnée au prix du challenge, gains
partagés sans plafond) et d'hypothèses favorables (retrait intégral
à 6 mois, firme qui paie toujours, temps gratuit, aucun échec pour
règle annexe). Elles disent : *si* un trader avait une espérance
nette exactement nulle après coûts — ce que presque personne n'a :
le sans-avantage réaliste est à −0,05R ou pire, car le coût par
trade dépasse souvent 0,05R et le brut moyen est déjà ≤0 (Barber :
−7 pb/jour en brut) — *alors* le billet vaudrait plus que son prix.
À −0,05R net, l'EV est négative dans tous les règlements (−282 à
−509 par tentative). Le remboursement du prix au 1er payout (FTMO)
améliore l'EV des seuls payés et ne change aucun signe ci-dessus.

## 3.3 Probabilité de survie après le passage (le vrai filtre)
| Espérance nette | Mise | Survie 6 mois (Hyper Growth) | Survie 6 mois (FTMO) |
|---|---|---|---|
| −0,05R | 0,5 % | 19,1 % | 36,6 % |
| −0,05R | 1 % | 8,1 % | 14,6 % |
| −0,05R | 2 % | 3,8 % | ~0 % (jour éliminatoire atteint tôt ou tard à 3 trades/jour) |
| +0,05R | 0,5 % | 76,6 % | 91,7 % |
| +0,10R | 0,5 % | 91,9 % | 98,7 % |

Passer est un événement de variance ; **rester** financé 6 mois est
un événement d'espérance. C'est exactement ce que montre le chiffre
FPFX : 14 % passent, ~7 % touchent un payout, et personne ne publie
la part de 2e année — nos calculs suggèrent qu'elle est très faible
sans avantage (survie composée : 8 % à 6 mois → quelques % à 2 ans).

# 4. LIMITES HONNÊTES
| Question | Réponse | Seuil / condition |
|---|---|---|
| Une approche a-t-elle une EV positive pour un trader **sans avantage** (brut ≈ 0, coûts réels payés, net ≈ −0,05R/trade ou pire) ? | **Non**, dans nos trois règlements et à toutes les mises : EV −282 à −509 par tentative de 540, avant même de compter le temps passé | Le seul levier (miser plus gros) plafonne P(passage) ~35 % mais effondre la survie du financé (4-9 %) |
| Pour un trader d'espérance nette **exactement 0,00R** ? | Le modèle idéal donne une EV positive (+400 à +1 300) grâce à l'asymétrie perte plafonnée/gain partagé | Mais : temps illimité supposé gratuit, firme solvable et payante à 100 %, aucun coût au-delà de 0,05R déjà couvert, retrait intégral. Aucune de ces hypothèses n'est garantie ; et presque aucun trader réel n'est à 0,00R net (la moyenne académique est nettement négative) |
| À partir de quel avantage l'EV devient-elle franchement positive ? | Vers **−0,02R à 0,00R net par trade** selon règlement et mise (interpolation de nos grilles), c'est-à-dire un avantage brut d'environ **+0,03R à +0,05R par trade si le coût est 0,05R** ; si le coût réel est 0,10R/trade, il faut ~+0,08-0,10R brut | À +0,05R net, le jeu devient largement positif à petite mise (P passage 75-96 %, survie 77-99 %) : ce n'est plus du jeu, c'est l'exploitation normale d'un edge |
| Peut-on savoir si un passeur donné avait un avantage ? | Non, pas sur un passage ni sur un payout : à mise 2-5 % sans avantage, P(passage) atteint 29-35 % par tentative | Il faudrait l'historique complet des essais et des trades — jamais public |
| Le temps est-il gratuit ? | Non, et il n'est pas compté dans les EV ci-dessus : à 0,25-0,5 % de risque, un passage sans avantage prend typiquement des centaines de trades (mois) ; le taux horaire implicite est négatif même dans plusieurs cas d'EV « positive » en euros | Toute EV devrait être relue en €/heure avant décision |
| La firme paiera-t-elle ? | Hors de portée des prix et des mathématiques : plaintes documentées de refus au 1er gros payout et de règles appliquées rétroactivement (études de firmes antérieures du projet) | Risque de contrepartie non chiffrable publiquement |

# 5. VERDICT EN 10 LIGNES
1. Oui, on peut passer sans avantage : c'est de la variance aidée par le règlement (jusqu'à ~35 % par tentative en Hyper Growth à grosse mise).
2. Non, passer ne rapporte pas sans avantage : survie à 6 mois de 4 à 19 %, EV de −282 à −509 par tentative de 540 une fois les coûts de trading payés.
3. Le règlement décide de presque tout : pause journalière et DD statique valent 2 à 3 fois plus de chances que terminaison journalière et double étape.
4. La mise optimale du sans-avantage est « assez grosse pour avoir une chance, pas assez pour mourir par le jour » — un optimum de loterie, pas de trading.
5. Les tentatives répétées transforment une petite probabilité en passage probable, au prix coût/tentative ÷ P : 1 400 à 12 000 par passage selon règlement et mise.
6. Le vrai filtre n'est pas le challenge, c'est les 6 mois qui suivent : <1 % des day traders ont l'avantage qui rend la survie probable (donnée académique auditée).
7. À espérance nette nulle exacte, le contrat a une valeur d'option positive sur le papier — mais cette hypothèse décrit presque aucun trader réel et ignore le temps, les refus de payout et les règles annexes.
8. Dès +0,05R net par trade, tout change : passage 75-96 %, survie 77-99 %, EV largement positive — le challenge devient une simple formalité d'exécution.
9. Le coût réel du jeu sans avantage : le prix des tentatives répétées + des mois de temps, contre une espérance négative ; c'est un divertissement payant, pas un investissement.
10. **Réponse honnête : sans avantage prouvé au préalable (après coûts, sur un volume de trades suffisant), il n'existe pas de façon rentable de jouer ce marché — seulement des façons de payer moins cher son billet de loterie. Seul un vrai avantage rend le jeu rentable, et il se prouve avant le challenge, pas pendant.**

---
Sources principales : Finance Magnates, « Only 7% of 300,000 Prop
Trading Accounts Achieved Payouts » (FPFX Tech, 2024) —
financemagnates.com ; Barber, Lee, Liu, Odean, « The Cross-Section
of Speculator Skill » (Journal of Financial Markets, 2014) et
« Learning, Fast or Slow » (2020), données Taïwan 1992-2006 ;
divulgations Topstep 2025 ; compilations PropFundHub/forexop 2026
(classées auto-déclarées dans le tableau §1). Aucun chiffre
auto-déclaré n'est présenté comme un fait dans ce rapport.
