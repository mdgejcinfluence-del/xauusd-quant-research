# ÉTUDE — Comment font ceux qui réussissent durablement en prop firm ?
Recherche documentaire (web, firmes, académique), aucun test de
stratégie. Chaque affirmation est classée : [A] données de firmes ou
académiques vérifiables, [B] témoignages/interviews (biais du
survivant), [C] marketing/vente (suspect par construction).

## 1. La réalité statistique d'abord [A]
- Taux de réussite d'un challenge : **5 à 20 % par tentative** selon la
  firme ; FTMO (CEO) : 8-10 % ; FPFX Tech (300 000 comptes, 10 firmes) :
  14 % financés, **7 % seulement touchent un payout**, payout moyen
  = 4 % de la taille du compte [1](https://www.tradeloggy.com/blog/how-many-prop-firm-traders-actually-succeed) [2](https://doesitpay.org/prop-firm-trading/research/).
- The Funded Trader (CEO) : 5-10 % passent, ~20 % des financés payés
  → **1-2 % des clients touchent un payout** [3](https://www.financemagnates.com/forex/only-1-in-20-traders-pass-prop-firm-challenges-reports-the-funded-trader/).
- Topstep (futures, disclosure 2025) : 16,8 % des évaluations passées,
  33,3 % des financés payés, **0,71 %** des comptes simulés promus en
  compte réel [1](https://www.tradeloggy.com/blog/how-many-prop-firm-traders-actually-succeed).
- Données FundedNext (bénéficiaires de payouts, fév. 2026) : win rate
  **médian 50 % en CFD** (63 % en futures) ; **82 % des bénéficiaires
  CFD ont eu au moins une semaine perdante** ; délai médian jusqu'au
  premier payout : 28 jours (CFD) [1](https://www.tradeloggy.com/blog/how-many-prop-firm-traders-actually-succeed).
- Cause d'échec dominante : **la perte journalière, pas la stratégie**.
  OneFunded : 78,7 % des échecs = breach de la perte journalière,
  15 % = drawdown max ; TFT : 71 % / 29 %. La mécanique type :
  revenge trading et doublement de taille après une perte
  [4](https://fortunly.com/statistics/prop-firm-challenge-pass-rate-statistics/) [5](https://onefunded.com/blog/trading-psychology/why-traders-fail-prop-firm-challenges/).
  → C'est EXACTEMENT ce que notre simulateur a trouvé 5 fois
  (61-82 % d'échecs "jour"). Le champ de bataille est le risque
  journalier intrajournalier, pas la cible de profit.

## 2. Ce que font ceux qui passent et durent [B, convergent avec A]
Les interviews de traders FTMO financés convergent de façon frappante,
et aucune ne parle d'un indicateur miracle [6](https://ftmo.com/en/blog/interviews-with-new-ftmo-traders/) [7](https://ftmo.com/en/how-do-our-best-ftmo-traders-trade/) :
- **Risque 0,25-1 % par trade** (le plus cité : 0,5 %) ; les gros
  comptes durables descendent à 0,13 % (trader FTMO 400 k$ : objectif
  2-3 %/mois, "10 %/mois est irréaliste").
- **Limite journalière personnelle à ~moitié de la limite firme**
  (arrêt à -2 % quand la firme autorise -5 %), arrêt après 2-3 pertes.
- **1 à 3 setups maximum, documentés**, sur 1-2 instruments connus
  (spécialisation extrême : un trader durable = GBPJPY seul, session
  New York seule) ; 1-3 trades/jour, patience, journal de trades.
- Familles de setups citées : continuation de tendance / break-retest
  de structure, "liquidity sweep + retournement" (SMC/ICT), analyse
  top-down (mensuel→M5), Fibonacci/structure — toujours avec stop
  structurel et R:R ≥ 1:2 visé.
- Marchés cités : **or (XAUUSD), Nasdaq/NQ, GBPJPY, EURUSD** — les
  mêmes que les nôtres. Horaires : Londres et New York, en évitant
  les minutes des annonces (règle firme + spreads).
- Le funded ne ressemble pas au challenge : ceux qui durent
  **ralentissent après le financement** (les données firmes montrent
  que la plupart des comptes meurent avant le 2e payout).

## 3. Ce que dit la recherche académique [A]
- Taïwan, 3,7 milliards de transactions (Barber et al.) : <1 % des
  day traders gagnent de façon prévisible après coûts ; le meilleur
  prédicteur du succès futur = **la performance passée et la
  concentration sur quelques instruments** (avantage informationnel
  local), pas le volume ni la sophistication
  [8](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=529063).
  ~5 % des day traders actifs sont positifs à un instant donné.
- La seule famille avec un siècle de preuves : le **trend following /
  momentum temporel diversifié** (AQR, 1880-2016 : positif chaque
  décennie, Sharpe ~0,4 net ; SG Trend Index : ~5 %/an net de frais
  élevés, DD -20 %) [9](https://fairmodel.econ.yale.edu/ec439/hurst.pdf).
  Rendements modestes, longs drawdowns, mais réels et audités.
  Notre test 121 l'a confirmé à notre échelle : sur NOS marchés CFD
  indiciels seuls (non diversifiés), il ne bat pas le buy & hold —
  la version qui marche est diversifiée multi-actifs/marchés, ce que
  nos données (4 marchés corrélés) ne permettent pas.

## 4. YouTube / influenceurs : le niveau de preuve est négatif [A]
- Étude Swiss Finance Institute (29 000 comptes) : 28 % des
  finfluenceurs sont compétents (+2,6 %/mois), **56 % sont
  "anti-compétents" (-2,3 %/mois)** — et ce sont eux qui ont le plus
  d'abonnés ; suivre les signaux crypto d'influenceurs fait moins
  bien qu'acheter Bitcoin les mêmes jours
  [10](https://finance.yahoo.com/news/most-finfluencers-lose-money-heres-201602985.html) [11](https://en.bitcoinhaber.net/crypto-influencers-signals-lag-behind-bitcoin-buys-study-finds).
- "Vérifié" ne veut pas dire audité : Myfxbook/Darwinex confirment que
  les chiffres correspondent au compte, pas qu'ils dureront
  [12](https://www.darwinexzero.com/blog/darwinex-zero-vs-myfxbook). Les vrais
  dossiers vérifiés (Darwinex, comptes audités) montrent des
  rendements annuels modestes et des DD visibles — jamais les
  "300 %/mois" des vidéos.
- Un test vendeur (EA commercial, donc [C] mais méthodologie proche
  de la nôtre : 1 321 variantes or M1 avec spread réel) trouve la
  même hiérarchie que la littérature : **breakouts (Donchian,
  range asiatique, Londres) tiennent hors-échantillon ; les rebonds
  RSI/Bollinger s'effondrent hors-échantillon** (-62R)
  [13](https://www.mql5.com/en/blogs/post/782288). À ne pas prendre
  comme preuve (conflit d'intérêt), mais convergent avec [A].

## 5. Les plaintes : l'autre moitié de la vérité [B]
Récurrents sur Reddit/forums (à lire comme des risques documentés,
pas des verdicts) : refus de payout au 1er gros montant après des
petits acceptés ; règles appliquées rétroactivement ou interprétées
au moment du payout (risque par "trade idea" 1 %, grid/martingale/
news définis après coup) ; comptes résiliés pour des trades
marginaux ; conseils des plaignants expérimentés : **petits retraits
fréquents, rester sous les radars, préférer les firmes futures
régulées** [14](https://www.reddit.com/r/Trading/comments/1qxa6nc/fundednext_manipulation_prop_firm_paid_me_5_times/) [15](https://www.reddit.com/r/Forex/comments/1nfprb5/ftmo_refused_my_payouts_as_a_maximally_allocated/).
Conséquence pratique : même avec un edge, la stratégie doit être
"ennuyeuse et conforme" (stops toujours posés, risque/trade faible,
pas de news, pas de stacking corrélé) pour être PAYÉE durablement.

## 6. Ce qu'on peut en tirer pour nous (pistes, pas conclusions)
1. **Le problème n°1 est déjà identifié chez nous comme chez eux** :
   survivre à la perte journalière intrajournalière. Toute stratégie
   candidate doit être conçue "daily-loss-first" (risque/jour
   structurellement ≤ 1-2 %, peu de trades, pas d'exposition pendant
   les annonces), avant même de regarder son rendement.
2. **Les familles que les gagnants déclarent utiliser** (break-retest
   / continuation de tendance, sweep de liquidité) sont proches de
   nos moteurs A/B déja testés — MAIS avec une différence majeure :
   exécution discrétionnaire multi-confluence, non mécanisable
   telle quelle. La version mécanique testable (breakout Donchian /
   range) est justement celle qui tient le mieux dans [13] et [A].
3. **La spécialisation 1 marché / 1 session** revient partout
   (GBPJPY-NY, or-Londres) — cohérent avec Barber (concentration =
   prédicteur de skill). Nos données les plus riches : USTECH et
   USDJPY en 1min, or en tick (corpus externe).
4. **Attentes calibrées** : les durables visent 2-3 %/mois avec
   DD contenu ; win rate médian des payés CFD = 50 %. Toute piste
   promettant plus vite est, statistiquement, du marketing [C].
5. Aucune de ces pistes ne dispense de notre protocole :
   préenregistrement, coûts réels, correction de multiplicité,
   forward démo. L'étude change l'ORDRE des hypothèses à tester,
   pas le standard de preuve.
