# PHASE 1 — BILAN COMPLET (aucun nouveau test)
Sources : registre (752 entrées), rapports finaux des campagnes.
« Coûts 2× » = scénario de coût doublé quand il a été calculé ;
n/d = non calculé à l'époque, pas reconstruit après coup.

## 1. Tableau de tous les tests
| Famille / test | Marché | Période | Trades | Résultat (scénario principal) | Coûts 2× | vs hasard | Verdict |
|---|---|---|---|---|---|---|---|
| Grid copié (TRADER_003) | XAUUSD (copieur) | relevé 397 trades | 397 | +8 125 $ réel copieur, mécanique prouvée ; datation des entrées : AUC ≤0,80, hasard 46e pct | n/a | 46e pct | NON identifiable |
| Risque défini XAUUSD (RISQUE-DEFINI-V1) | XAUUSD | 2010-2026 (corpus tick) | milliers | espérance ≈ 0 après coûts ; hors-échantillon 2026 négatif 8/8 mois | négatif | ~hasard | REJETÉ |
| MA-064→071 (microstructure, bid/ask, datation) | XAUUSD | tick/M1 | — | MA-064 P1 +89 PF 1,81 mais DD −46 ; MA-071 AUC 0,549 | n/d | ≤ hasard | REJETÉS / scellés |
| Fade USTECH (failed auction) | USTECH 1min | 2022-2026 | 0 signal | aucun signal généré | n/a | n/a | REJETÉ |
| R123 (R1 range-break filtré, R2 RSI2/VWAP, R3 fin de séance) | USTECH 1min | 2022-2026, test lu 1× | — | R1 test −0,094R ; survie seulement si coût ≤3,4 bp | négatif | < seuil | REJETÉS (3) |
| CAL-110/111/112 (calendrier) | USTECH | 2022-2026 | — | C1 −0,229R, C2 −0,424R, C3 −0,322R | négatif | < seuil | REJETÉS (3) |
| TREND-113 (MA200 long/flat) | USTECH D1 | 2012-2026 | — | +70,2 %, DD −10,4 % vs B&H +57,0 % DD −37,4 % (seg. test) | n/d | n/d | REJETÉ (stabilité MA250) |
| PROPFIRM-114 (MA200 + vol cible) | USTECH D1 | 2e moitié lue 1× | fenêtres | P(challenge) 20,3-21,7 % (critère 40 %) | n/d | hasard 18,9 % | REJETÉ |
| PORTEFEUILLE-115/116/117 (tendance 4 marchés + vol) | USTECH/US500/DAX/USDJPY D1 | 2012-2026 | fenêtres | P max 12,7 % à levier 3× ; B&H 14,4 % au-dessus | n/d | ≈ hasard | REJETÉS (3) |
| AB-118 (A = MA200, B = RSI2 en tendance) | 4 marchés D1 | dev/val/test lu 1× | B : 262 | B : +0,088R, PF 1,51 (3 segments >0) ; A+B Sharpe 0,55 < B&H 0,69 | n/d | hasard 80,9e pct (< p90) ; p≈0,040 | REJETÉ |
| LIBRE-119/120 (A+B, levier, challenge) | idem | 2e moitié lue 1× | fenêtres | P = 10,4 % (63 j), 10,2 % (126 j) ; échecs jour 73-77 % | n/d | bootstrap 14,0 % | REJETÉS (2) |
| CLASSIQUES-121 (TSMOM 252 j) | 4 marchés D1 | 2012-2026 | — | total −8,4 %, Sharpe −0,05 (B&H +180 %/0,66) | n/d | p n.s. | REJETÉ |
| CLASSIQUES-122 (dual momentum) | indices D1 | 2012-2026 | 4 épisodes | +43,9 %, Sharpe 0,25 (B&H 0,69) | n/d | p = 0,41 | REJETÉ |
| CLASSIQUES-123 (paires z60) | USTECH/US500 | 2012-2026 | 36 | −32,9 %, Sharpe −1,01 (spread non stationnaire) | n/d | t = −2,15 (négatif) | REJETÉ |
| OVERNIGHT-124 (long clôture→ouverture) | USTECH 1min | 2022-2026 | 1 485 nuits | brut +5,68 bp/nuit, Sharpe 1,09 ; à 5 bp : +0,68 bp, p = 0,376 | 10 bp : −47 % | p = 0,0042 brut | REJETÉ |
| ORB-125 (opening range 30min) | USTECH 1min | 2022-2026 | 1 045 | à 2 bp : +0,074R, PF 1,15, Sharpe 0,75, DD −10,2 % | 4 bp : +0,032R ; 5 bp : +0,010R | p = 0,035 (seuil 0,0004) | REJETÉ comme edge |
| FIBO-126 (Deleuze 38,2 M45) | XAUUSD M1 bid/ask | 2021-2026 (34 mois) | 194 | spread réel inclus : +0,139R, PF 1,21, compte +13,7 % vs **B&H +88,3 %** | +5 bp slip : +0,029R | p = 0,130 | REJETÉ |
| CHALLENGE-127 (ORB-125 en challenge) | USTECH | 2022-2026 | 1 045 fenêtres | The5ers-type : 88,8 % passage, médiane 7,5 mois ; FTMO : 96,8 %, 13,2 mois | voir VERIF | hasard 21 % (2 bp) | CANDIDAT (pas un edge) |

## 2. D'où vient chaque résultat (décomposition)
- **Grid copié / risque défini** : l'entrée ne contient pas
  l'information (AUC ~0,5-0,8, hasard 46e pct) ; les gains du
  copieur viennent de la **structure** (grille + tenue des pertes,
  190/191 paniers gagnants, flottant −2 277 $) = risque de queue
  caché, pas un avantage d'entrée. Coûts : tuent l'espérance dès
  qu'un stop réel est imposé (≈0 après coûts).
- **Intraday indices (R123, CAL, fade)** : entrée/direction ≈ hasard
  ou négative après coûts (−0,09 à −0,42R) ; la **structure ne
  compense pas** : à 1min, le coût (≥3 bp) dépasse l'effet brut.
  Régime : 2022 baissière séparée, négative aussi. Chance de
  trajectoire : aucune famille positive sur 3 segments.
- **Tendance lente (TREND, PROPFIRM, PORTEFEUILLE, classiques)** :
  l'entrée (MA200/momentum) capte la **prime de risque** (direction
  = bêta haussier) ; en rendement/DD elle bat parfois le B&H (TREND :
  +70 %/−10 % vs +57 %/−37 %), mais le **Sharpe requis pour un
  challenge dépasse le réalisé d'un facteur ~3,5** (2,17 requis vs
  0,61) ; dès qu'on dimensionne pour la cible, la **perte
  journalière intrajournalière tue 61-77 % des fenêtres**. Le levier
  ne crée pas d'avantage, il avance la date de mort.
- **Réversion en tendance (moteur B)** : seul signal d'entrée
  positif sur 3 segments (+0,088R) ; décomposition : effet réel
  mais petit devant le bruit (hasard 80,9e pct), **régime-dépendant**
  (2018 −0,178R, 2022 −0,450R), fragile au seuil (RSI<5 : −0,001R).
- **Nocturne (124)** : effet d'**horaire/structure** réel en brut
  (+5,7 bp/nuit, Sharpe 1,09 vs 0,49 B&H) ; 46,9 % de nuits
  positives seulement → quelques grandes nuits ; **coût
  d'équilibre 5,68 bp/nuit** : à 5 bp il ne reste rien de
  significatif (p = 0,376).
- **ORB-125** : entrée légèrement positive (+0,074R à 2 bp,
  4 années/5 positives) ; la performance challenge vient à **~50 %
  de la structure** (risque 0,5 %, 1 trade/jour, pire jour −1,13 %,
  temps illimité : hasard conditionné 21 %, espérance nulle même
  trajectoire 43,7 %) et ~50 % de l'espérance. Direction : shorts
  +59,5R vs longs +17,9R — suspect de trajectoire.
- **FIBO-126** : entrée positive (+0,139R, spread réel payé) mais
  **régime/bêta** : 1/6 seulement du buy & hold (+13,7 % vs +88,3 %) ;
  le timing retire de la valeur pendant un marché haussier.

## 3. Faits établis / non établis / impossibles à savoir
ÉTABLIS (confiance haute, répliqués ≥2 campagnes) :
1. La contrainte qui tue en challenge est la **perte journalière
   intrajournalière**, pas le DD total : 61-82 % d'échecs « jour »
   chez nous ; 71-79 % dans les données firmes (300 k comptes).
2. Aucune entrée intraday 1min testée sur USTECH (fade, range,
   RSI/VWAP, calendrier, fin de séance) ne survit à ≥3 bp de coût.
3. Le buy & hold indiciel/or bat en Sharpe ou en rendement net
   toutes les règles testées sauf MA200 en ratio rendement/DD.
4. Les effets bruts réels mais petits existent (nocturne +5,7 bp,
   ORB +0,12R brut, RSI2-tendance +0,09R) — tous sous le seuil de
   significativité après correction, tous sensibles aux coûts.
5. Dimensionner à ≤0,5 % de risque réel/jour rend la perte
   journalière quasi non contraignante (pire jour ORB −1,13 %).
NON ÉTABLIS : qu'un de ces effets persiste hors 2012-2026 / hors
échantillon ; que le moteur B ou ORB aient une espérance > 0
(p = 0,04 et 0,035, seuils exigés 0,0004) ; que le nocturne survive
à un spread réel ; toute rentabilité en argent réel.
IMPOSSIBLES À SAVOIR AVEC DES PRIX SEULS : spread/commission/swap
réels HFM (jamais reçus) ; comportement de payout d'une firme
donnée ; l'impact des annonces (pas de calendrier) ; la profondeur/
carnet ; si les seuils « propres » (RSI<5) cachent un effet que
notre puissance (≈2 000 trades requis) ne peut pas voir.

## 4. Seuils quantifiés
- **Coût maximal de survie** : R1 ≈ 3,4 bp ; ORB-125 ≈ 5 bp
  (espérance → 0 ; à 6 bp le passage challenge tombe à 11 %) ;
  OVERNIGHT = 5,68 bp/nuit ; FIBO : +0,03R restant à +5 bp de
  slippage au-delà du spread réel ; intraday 1min en général : ≤3 bp.
- **Sharpe requis vs réalisé** : objectif +15 %/63 j sans dépasser
  le DD : Sharpe ≈ 2,17 requis, 0,61 réalisé (PORTEFEUILLE) ;
  challenge +10 % DD 6 % à risque 0,5 % : atteignable avec Sharpe
  ~0,75 (ORB, médiane 7,5 mois) mais pas en 30-60 j ; FTMO 10+5 % :
  médiane 13,2 mois au même risque.
- **P(passage) SANS avantage, selon le règlement** : Hyper Growth
  (pause −3 %, DD statique −6 %, temps illimité) : hasard
  conditionné 21 % à 2 bp, 13,5 % à 3 bp, 9,2 % à 4 bp (sur fenêtres
  terminées) ; espérance nulle même trajectoire : 43,7 %. Règlement
  à **terminaison journalière −4 % intrajournalière** avec
  dimensionnement « pour la cible » : nos simulateurs donnent des
  passages au niveau du hasard ou en dessous (PROPFIRM : stratégie
  20 % vs hasard 18,9 % ; LIBRE bootstrap 14 %) et 61-82 % de morts
  par le jour. Statique vs trailing (même stratégie) : 10,4 % vs
  9,0 % (LIBRE-119) — le trailing coûte ~1-2 points ; la variable
  dominante reste la perte journalière, pas le type de DD total.

## 5. Biais et inventaire des données
- **Compteur de multiplicité : 127 tests** comptés et corrigés
  (Bonferroni par campagne, seuils 0,05/N). Registre : 752 entrées.
  À ajouter en honnêteté : 102 combinaisons du programme EDGE
  préenregistrées jamais exécutées (ne créent pas de biais de
  sélection, mais bornent le programme) ; les études descriptives
  (marchés, Deleuze, gagnants) ont « regardé » les données sans
  compter comme tests — elles ont orienté le choix des familles
  (biais de sélection assumé et déclaré pour ORB-125).
- **Données DÉJÀ LUES** : XAUUSD tick/M1 2010-2026 (corpus externe +
  34 mois bid/ask dans le dépôt) ; USTECH 1min 2022-2026 (lu par
  ≥8 campagnes) ; D1 USTECH/US500/DAX 2012-2026, USDJPY 2022-2026 ;
  relevé copieur 397 trades. Toute réutilisation est du in-sample.
- **Données JAMAIS LUES** : segment test du programme EDGE
  (2025-09-26→2026-08-31, M1 XAUUSD/EURUSD/USDJPY, protocole
  scellé — son ouverture exige une décision explicite) ; packs
  exogènes scellés du registre (jamais ouverts) ; tout instrument
  hors XAUUSD/EURUSD/USDJPY/USTECH/US500/DAX ; toute donnée postérieure
  à 2026-08-31 (le futur = seule source vierge illimitée, via forward).

## 6. Conclusion en 10 lignes
1. Après 127 tests corrigés, aucun edge n'est validé ; ce n'est pas un manque d'essais, c'est un résultat.
2. Les entrées intraday 1min sur indices meurent par les coûts (≤3 bp de marge) avant de mourir par le hasard.
3. La tendance lente capte la prime de risque sans la battre en Sharpe ; le levier transforme ce déficit en mort journalière.
4. Le seul signal d'entrée positif et répété (réversion en tendance) est trop petit et trop régime-dépendant pour être prouvé avec nos données.
5. Les effets d'horaire (nocturne) et de cassure (ORB) sont réels en brut, de l'ordre du coût d'exécution réel — inconnu faute d'export HFM.
6. En challenge, la variable décisive n'est pas l'entrée : c'est le risque journalier (0,5 % réel rend la perte journalière non contraignante).
7. Le règlement de la firme vaut de l'argent : à stratégie égale, pause journalière + DD statique ≈ 89 % de passages simulés, terminaison journalière ≈ niveau du hasard.
8. Le buy & hold reste la référence imbattue ; toute « stratégie » qui ne le bat pas nette de coûts est un emballage du bêta.
9. Il ne reste que deux gisements honnêtes : des données jamais lues, ou le temps forward — aucun raccourci rétrospectif.
10. Le bilan justifie des hypothèses nouvelles testées sur vierge/forward, à effet attendu faible et coût mesuré d'abord — ou de conclure qu'il n'y a rien, ce qui reste une issue acceptable.
