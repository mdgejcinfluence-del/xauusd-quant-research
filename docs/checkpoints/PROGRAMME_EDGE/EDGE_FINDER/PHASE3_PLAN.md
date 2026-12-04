# edge_finder — PHASE 3 : PLAN D'USAGE (rien exécuté)
Aucun test de marché, aucune lecture de verrou, aucune règle
modifiée. Les puissances sont analytiques (formules de la Phase 2),
les corrélations de panel sont des scénarios déclarés : seules
corrélations RÉELLEMENT mesurées chez nous = indices entre eux
0,66-0,92, USDJPY ≈ −0,13 (étude des marchés).

## 1. Inventaire des marchés D1 ≥ 15 ans réellement téléchargeables
Voie d'accès du projet : Dukascopy via CI (direct impossible depuis
le sandbox). Disponibilités à confirmer par un job d'inventaire CI
(étape 0, pas encore faite — les sondes rapides sont non fiables,
leçon du projet). Classement par force de raison économique du
signal visé × qualité de données :
| Classe | Marchés (≥15 ans attendus) | Signal prioritaire (raison) | Qualité / ce qui manque |
|---|---|---|---|
| Devises majeures | EURUSD, GBPUSD, USDJPY*, AUDUSD, USDCHF, USDCAD, NZDUSD (2003+) | tendance + carry (écarts de taux) | Excellente liquidité ; **carry/swap absent de nos données** (à construire depuis les taux ou l'export broker) ; *USDJPY déjà lu |
| Indices monde | USA500*, USATECH*, DEUIDX*, UK100, JPN225, FRA40, AUS200, ESP35, HK50 | tendance (prime de risque) | Bonne ; **déjà lus : US500/USTECH/DAX** ; dividendes/roll CFD vs futures à documenter |
| Métaux | XAUUSD*, XAGUSD, cuivre | tendance | Or déjà lu ; argent/cuivre vierges ; roll futures non inclus en CFD |
| Énergie | WTI, Brent, gaz naturel | tendance + saisonnalité (gaz, documentée) | Historique Dukascopy plus court/irrégulier à vérifier ; contango non capté en CFD spot |
| Agricoles | maïs, blé, soja (selon dispo Dukascopy, incertain) | saisonnalité (récoltes, documentée) | Disponibilité incertaine, trous fréquents ; à confirmer en inventaire |
| Taux/obligations | Bund/BTP/T-Note via CFD (dispo limitée) | tendance + carry | Le plus faible : historique CFD court, le vrai signal exige les futures (roll) — **manquant structurel** |
| Crypto | BTCUSD (2017+), ETH (2018+) | tendance | **< 15 ans : hors critère** ; volatilité extrême, coûts élevés |
Manque général : aucun volume fiable en CFD, aucun carnet, swaps
réels seulement via l'export MT5 annoncé (USTECH/XAUUSD d'abord).

## 2. Puissance par marché et en panel (détection à 80 %)
Tendance D1 (position quotidienne) — effet minimal détectable en
Sharpe annualisé (15 ans / 20 ans) :
| Seuil | Seul | Panel N=10 (ρ=0,25) | N=20 | N=30 | N=50 | N=30 indices seuls (ρ=0,7) |
|---|---|---|---|---|---|---|
| Hérité 127 | 1,09 / 0,94 | 0,62/0,54 | 0,58/0,51 | 0,57/0,49 | 0,56/0,49 | 0,92/0,79 |
| Famille 7 tests | 0,85 / 0,74 | 0,49/0,42 | 0,46/0,40 | 0,45/0,39 | 0,44/0,38 | 0,72/0,62 |
Trades type RSI2 (40/an, σ=1R) — MDE en R/trade (15/20 ans) :
seul 0,17/0,15 (hérité) ; panel N=30 : **0,06/0,05** — c'est le seul
design où nos tailles d'effet historiques (+0,07-0,09R) deviennent
détectables. Nocturne (σ≈45 bp/nuit) : seul, 5,3 bp à 5 ans,
3,1 bp à 15 ans (hérité) — l'effet mesuré (+5,7 bp) n'est
détectable que sur très longue période déjà lue, donc jamais
prouvable chez nous. Leçon du panel : au-delà de N≈20-30, la
corrélation plafonne le gain (N effectif ~4 en tendance) ; un panel
d'indices seuls (ρ=0,7) ne sert presque à rien.

## 3. SEUIL — options présentées, AUCUNE appliquée (votre choix)
| Option | Seuil par test | Conséquence puissance | Conséquence faux positifs |
|---|---|---|---|
| A. Compteur hérité 127 (statu quo) | 0,05/127 = 0,000394 | MDE ci-dessus (Sharpe ≥0,94 seul à 20 ans) | mesuré Phase 2 : 0 % [IC95 ≤0,38 %] ; risque projet inchangé |
| B. Famille séparée « marchés jamais lus » (7 signaux préenregistrés, compteur neuf) | 0,05/7 = 0,0071 | MDE −20 à −30 % (Sharpe 0,74 seul, 0,39 en panel 30) | le risque projet total monte : deux familles à 5 % ≈ **9,8 %** de chance d'au moins une fausse découverte « projet » ; les 127 anciens tests ne protègent plus les nouveaux — à assumer par écrit |
| C. Hiérarchique : panel d'abord au compteur hérité ; si le panel survit, marchés individuels en FDR (q=5 %) dans la famille | mixte | panel testé au seuil dur (là où la puissance est), détail ensuite moins cher | FDR contrôle la proportion de faux parmi les déclarés, pas la probabilité globale ; risque intermédiaire, interprétation plus complexe |
Je ne change rien tant que vous n'avez pas choisi. Mon avis
d'agent, pour trancher : **C** si l'objectif est la tendance/carry
en panel, **B** seulement si vous acceptez explicitement le risque
projet à ~10 %, **A** si la priorité est de ne jamais annoncer un
faux edge.

## 4. Coûts plausibles par marché (bp par aller-retour, CFD typiques — à remplacer par l'export réel)
| Marché | Spread+slippage plausible | Swap | Signaux survivant au filtre 2× (effet brut > 2× coût) |
|---|---|---|---|
| FX majeures | 0,5-1,5 bp | oui (carry = le signal ou le coût selon sens) | tendance, RSI2-panel, carry ; nocturne seulement si ≤2,8 bp tout compris |
| Indices | 1-4 bp (US500 bas, HK/ESP haut) | financement quotidien | tendance, breakout ; nocturne borderline |
| Or/argent | 2-4 bp | oui | tendance ; FIBO-type déjà mesuré : survit au spread réel mais pas au B&H |
| Énergie/agricoles | 3-8 bp | roll non capté | tendance lente uniquement |
| Crypto | 10-50 bp | élevé | presque rien au filtre 2× |
Ce qui manque pour connaître : l'export MT5 (annoncé), les swaps
par symbole de la firme visée, et pour le carry les séries de taux.

## 5. Conclusion honnête
Avec ces données et cet outil : **on peut espérer certifier un
effet de tendance/carry EN PANEL (Sharpe groupé ~0,4-0,5, soit la
taille documentée par un siècle de littérature) si le seuil C ou B
est choisi ; on ne peut pas certifier d'effet de trade de
+0,05-0,1 R marché par marché, ni le nocturne, ni quoi que ce soit
en intraday 1min (coûts), ni la crypto (historique et coûts).**
Ne valent PAS la peine d'être lancés : nouveaux signaux intraday
sur indices déjà lus ; chasse au signal sur un marché unique ;
saisonnalité fine (jour de semaine) marché par marché ; tout ce
dont l'effet attendu < 2× le coût plausible. Si le seuil A est
conservé, la réponse est « peu de chose » : seuls des effets
énormes (Sharpe ≥ ~0,9) seraient certifiables — ils n'existent
probablement pas dans ces données.

## 6. Plan de lecture (ordre proposé, vierges préservés)
1. Inventaire CI des disponibilités réelles (aucune lecture de
   prix : métadonnées seulement).
2. Recherche (segment 60 %) : panel devises+indices vierges
   (GBPUSD, AUDUSD, USDCHF, USDCAD, NZDUSD, UK100, JPN225, FRA40,
   AUS200, XAGUSD) sur tendance/carry/RSI2-panel — jamais les
   marchés déjà lus.
3. Validation (20 %) : une seule passe, signaux survivants only.
4. Verrou de chaque marché : intact jusqu'à hypothèse nommée ;
   le segment scellé EDGE reste hors de ce plan (décision séparée,
   EURUSD seul propre, ne pas brûler — Phase 2 des hypothèses).
5. Forward démo en parallèle dès qu'un survivant existe (coûts
   réels mesurés sur l'export MT5 quand il arrive).
