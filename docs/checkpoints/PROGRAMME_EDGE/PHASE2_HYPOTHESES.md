# PHASE 2 — HYPOTHÈSES (formulées, AUCUNE lancée en test)
Filtre appliqué (instruction utilisateur) : effet brut attendu
≥ 2× le coût plausible, sinon pas de test. Coût « plausible » tant
que l'export MT5 n'est pas arrivé : 2-5 bp par aller-retour sur
indices/or en CFD (fourchette des campagnes précédentes).

## Conclusion préalable (point 4 de la mission)
**Aucune nouvelle hypothèse n'est justifiée EN TEST tant que le
coût réel n'est pas mesuré.** Raison chiffrée : nos trois effets
bruts survivants valent +5,7 bp/nuit (nocturne), +0,116R brut/trade
(ORB, seuil de survie ~5 bp) et +0,088R (RSI2-tendance). Le premier
passe le filtre 2× seulement si le coût réel ≤ 2,8 bp ; le deuxième
seulement si ≤ ~3,5 bp ; ces deux nombres sont exactement ce que
l'export MT5 annoncé va mesurer. Lancer un test avant = risquer de
tester une hypothèse déjà morte par les coûts, et brûler des
données vierges pour rien. Les hypothèses ci-dessous sont donc
classées et prêtes, mais **gatées** : le classement final et le
go/no-go de la Phase 3 se feront avec le coût réel en main.

## Classement (raison économique × effet/coût)
### H1 — Prime nocturne des indices (USTECH/US500) : rang 1, CONDITIONNELLE
- Qui paie qui : l'investisseur qui veut être exposé le matin paie
  l'ouverture ; flux d'information et de couverture hors séance
  (résultats après clôture, futures 24h, demande non-US). L'asymétrie
  mesurée (hors séance +104 % vs séance −25 %, 2022-2026) a une
  littérature équivalente (overnight/intraday US documenté).
- Règle figée candidate : long clôture RTH → ouverture RTH suivante,
  1×, sans paramètre (c'est OVERNIGHT-124, déjà rejetée sur ces
  données : la NOUVELLE hypothèse ne porte pas sur l'effet, mais sur
  sa survie au coût réel mesuré + forward).
- Effet brut : +5,68 bp/nuit. Passe le filtre 2× si coût A/R réel
  ≤ 2,84 bp. Sinon : morte sans test.
- Prédiction falsifiable : espérance nette (coût réel MT5 inclus)
  ≥ +1,5 bp/nuit en forward ; rejet si ≤ 0 sur 250 nuits.
- Données vierges : **forward uniquement** (les données 2022-2026
  ont servi à formuler). Forward requis : pour détecter +1,5 bp
  avec l'écart-type nocturne mesuré (~45 bp), il faut ≈ 5 600 nuits
  à alpha 5 % — **impossible à prouver en forward humain**. Détectable
  en 1 an (250 nuits) : ≈ ±7 bp. Conséquence honnête : H1 ne pourra
  jamais être « prouvée » par nous ; elle ne peut qu'être réfutée
  vite (si le coût la tue) ou accumulée comme pari documenté. Cela
  la rétrograde de fait derrière H2 pour l'usage du segment scellé.

### H2 — Cassure de range d'ouverture transposée à un indice jamais lu (US500 ou DAX, 1min) : rang 2, la mieux testable
- Qui paie qui : le flux institutionnel d'ouverture (exécution des
  ordres accumulés, VWAP de début de séance) crée une inertie
  intrajournalière ; la cassure du range initial trie les journées
  de tendance des journées de range. C'est la famille d'ORB-125,
  mais l'hypothèse est nouvelle : elle prédit que l'effet est un
  fait de **microstructure d'ouverture**, pas un artefact USTECH.
- Règle figée : identique en structure à ORB-125 (range 30 min de
  la séance cash locale, stop opposé, sortie clôture, 1/jour,
  risque 0,5 %) appliquée à un instrument dont nous n'avons JAMAIS
  lu le 1min (collecte CI Dukascopy à faire, historique complet
  disponible d'avance : c'est du vierge rétrospectif propre).
- Effet attendu (transposé, à confirmer) : ~+0,07 à +0,12R brut/
  trade ; passe le filtre si coût réel ≤ 3,5 bp (à mesurer sur
  l'export pour USTECH, transposé prudemment).
- Prédiction falsifiable : espérance nette ≥ +0,04R après 4 bp ;
  rejet si ≤ 0 ou si p > seuil corrigé, ou si positif uniquement
  en short comme sur USTECH (signe d'artefact).
- Puissance : ~250 trades/an → détectable en 1 an : 0,21R ; pour
  prouver +0,07R il faudrait ~2 000 trades (8 ans). Le test sur
  historique vierge complet (10+ ans, ~2 500 trades) est donc la
  seule voie puissante : d'où l'intérêt de l'instrument jamais lu.

### H3 — Réversion courte en tendance (type moteur B) sur D1 : rang 3, meilleur ratio effet/coût, pire puissance
- Qui paie qui : le vendeur impatient après une chute de 2 jours
  dans une tendance haussière paie le fournisseur de liquidité ;
  sur-réaction documentée (VR20 0,72-0,81 chez nous, littérature
  Connors). Coût quasi nul relativement aux mouvements D1
  (quelques bp contre des stops de 1-3 %) : **c'est la seule
  hypothèse dont le filtre 2× est déjà quasi certain**.
- Mais : effet mesuré +0,088R avec écart-type ~1R → ~800 trades
  pour le prouver ; au rythme D1 (~35 trades/an/marché), même en
  forward multi-marchés : > 5 ans. Testable sur historique vierge
  uniquement si un instrument D1 jamais lu convient (nos D1
  indices/or sont lus). Rang 3 : gardée, non prioritaire.

## Le segment scellé EDGE (point 2) : NE PAS BRÛLER MAINTENANT
- Ce qu'il contient : M1 XAUUSD/EURUSD/USDJPY, 2025-09-26→2026-08-31,
  protocole EDGE scellé. Usage unique, une seule hypothèse.
- État réel de sa virginité (à dire clairement) : **déjà entamée**.
  XAUUSD 2026-01→05 a été lu par FIBO-126 ; USDJPY 1min a été lu
  par l'étude intrajournalière et le portefeuille (D1). Le seul
  instrument encore propre dans le segment est **EURUSD**.
- Quelle hypothèse le mériterait ? Aucune des trois ci-dessus ne
  s'y prête bien : H1 y est hors sujet (pas d'indice), H2-EURUSD
  (range d'ouverture européenne) n'attend que ~150 trades sur
  11 mois → effet détectable ≈ 0,24R, très au-dessus de l'effet
  attendu (~0,1R) : **le brûler maintenant produirait un résultat
  non concluant, et l'on perdrait** : (i) la seule fenêtre vierge
  préenregistrée du projet, (ii) la possibilité de tester la
  future meilleure hypothèse (celle qui émergera quand le coût
  réel sera connu) sur du vierge, (iii) la valeur du protocole
  EDGE lui-même (ses 102 combinaisons jamais exécutées).
- Décision proposée : le segment reste scellé. Son usage sera
  décidé en Phase 3, avec le coût réel en main, pour l'hypothèse
  alors la mieux classée dont l'effet attendu ≥ 0,24R ou dont le
  design convient à ~200 observations — sinon il reste scellé.

## Temps de forward et effets détectables (point 3, résumé)
| Hypothèse | Forward 8 sem. | Forward 1 an | Pour « prouver » (alpha 5 %, puiss. 80 %) |
|---|---|---|---|
| H1 nocturne | ±22 bp (rien) | ±7 bp | ~5 600 nuits ≈ 22 ans : impossible |
| H2 ORB transposé | 0,52R (exécution seule) | 0,21R | ~2 000 trades : historique vierge requis |
| H3 RSI2 D1 | ~5 trades (rien) | ~0,35R | ~800 trades : > 5 ans multi-marchés |
Le forward démo sert donc à mesurer coûts/exécution et à réfuter,
jamais à valider ces tailles d'effet. Toute validation ne peut
venir que d'historiques vierges longs (H2) — ou ne pas venir.

## Point 5 (export MT5 à venir) : déjà prévu, sans rien modifier
Dès réception de l'export (M1 + spread, USTECH et XAUUSD), seront
recalculés tels quels, sans toucher aux règles : (i) espérance et
seuil de survie d'ORB-125 au spread réel minute par minute (entrée/
sortie au bid/ask de l'export, comme FIBO-126) ; (ii) espérance
nette de la jambe nocturne au spread réel de 16h00 et 9h30 ; (iii)
reclassement H1/H2 et go/no-go Phase 3 avec ces coûts. Ces
recalculs seront préenregistrés avant exécution, comme toujours.
