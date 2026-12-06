# IC001_ACADEMIC_RESEARCH — travaux académiques pertinents (sources, méthodes, limites)
Niveaux : A = relu par les pairs, données larges ; B = académique
ciblé ; C = praticien/presse spécialisée. Aucun résultat inventé ;
aucune généralisation actions→XAUUSD sans étiquette.
## Momentum temps-série (horizon mensuel) — niveau A
Moskowitz, Ooi & Pedersen (2012, J. Financial Economics) : persistance
des rendements 1–12 mois sur 58 futures liquides, or (COMEX) inclus
dans les matières premières ; renversement partiel au-delà. Mécanisme
proposé : sous-réaction puis surréaction différée. LIMITE pour IC :
horizon MENSUEL, portefeuilles diversifiés, futures d'échange — ne dit
rien d'une impulsion de 30 minutes sur un CFD. Notre propre PANEL-C1
(TSMOM252, préenregistré, NON lancé) couvre cet horizon : IC est
intraday ou n'est pas (voir FAILURE_MODES, risque de duplication).
## Momentum intraday (horizon demi-heure) — niveau A
Gao, Han, Li & Zhou (2018, J. Financial Economics) : sur SPY 1993–2013,
le rendement de la première demi-heure prédit celui de la dernière
demi-heure (R² ≈ 1,6 %, plus fort les jours volatils, à fort volume et
d'annonces). Baltussen et al. (2021, JFE) : même motif sur 60+ futures
(1974–2020), attribué à la demande de couverture delta (gamma négatif)
en fin de séance, avec renversement partiel les jours suivants.
Réplication publique postérieure : effet présent 2000–2012, ABSENT
2013–2019 sur SPY — un motif publié peut s'éteindre. LIMITE : effet de
STRUCTURE DE SÉANCE (premier→dernier), pas « toute impulsion continue ».
## Autocorrélation intraday courte — niveau A/B, défavorable naïf
Heston, Korajczyk & Sadka (2010, J. Finance) : retournement aux lags
courts (imbalances de liquidité < 1 h, bid-ask bounce), continuation
aux multiples exacts d'un jour. Baule, Schlie & Zhou (2025, WP) :
autocorrélations intraday majoritairement NÉGATIVES, minimum vers
15 minutes ; continuations seulement en sub-minute, gros titres, stress
et première demi-heure. Dong et al. (2017) : autocorrélation plus
négative l'après-midi (demande de liquidité) que le matin (information).
Conséquence directe pour IC : à 5–30 minutes, l'hypothèse nulle
honnête est le RETOURNEMENT, pas la continuation. Une impulsion qui
continue doit être distinguée d'un choc de liquidité qui se résorbe.
## Impact de prix et flux — niveau A (mécanismes, non observables ici)
Glosten-Milgrom / Kyle (cadres canoniques) : l'impact informationnel
persiste, l'impact de liquidité se résorbe — c'est LA distinction
théorique impulsion vraie/illusion. Mais elle exige le flux signé,
inobservable sur notre flux CFD (voir MICROSTRUCTURE).
## Clustering de volatilité — niveau A
L'amplitude future est prévisible (GARCH/HAR, déjà établis en VEX-001)
sans que le signe le soit : après une impulsion, on sait surtout qu'il
bougera encore, pas dans quel sens. C'est le résultat VEX-004 interne.
## Post-news drift — niveau B/C pour l'or spécifiquement
La littérature or-annonces documente des réactions en phases (spike,
digestion, tendance de séance) et un canal taux réels ; les amplitudes
30 minutes post-CPI/NFP (~21 points médians rapportés sur 24 sorties
2025-26 par une source praticienne, niveau C, non auditée) confirment
l'amplitude, pas une continuation tradable nette de spreads élargis.
## Ce que la science ne donne pas
Aucune étude relue par les pairs ne démontre, sur XAUUSD CFD en
minutes-heures, une continuation nette de coûts après détection
causale d'impulsion. Le fardeau de preuve est sur IC-002.
