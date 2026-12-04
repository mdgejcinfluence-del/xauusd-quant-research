# RAPPORT FINAL DU PROJET — META ALPHA (clôture)

Aucun modèle validé. Aucun edge rentable démontré. Démo uniquement,
aucun argent réel, aucun ordre. Ce rapport fige l'état final ; les
règles rejetées ne seront pas retouchées.

## 1. Tous les tests faits et leurs verdicts

| Campagne | Objet | Résultat clé | Verdict |
|---|---|---|---|
| MA-058 → MA-071 | Réplication du trader copié (397 trades, 191 paniers), datation des entrées (tick, M1, bid/ask, état du compte), captures partielles/breakeven | Mécanique copiée prouvée (H4 95,5 %, grille 3,28 USD, edges 1,4-1,5 USD) ; datation : AUC ≤ 0,80, hasard conditionné au 46ᵉ percentile (timing ≈ hasard) ; AUC test bid/ask 0,549 | Mécanique comprise, **entrée non reproductible** |
| STRATÉGIE-TRADER003 | Robot autonome répliquant la mécanique | Novembre figé : −361,11 USD (lot 0,01) | **Validation échouée** |
| ALGO V1 (XAUUSD) | Grille propre, lot 0,01, capital 5 000 | Oct. +1 009, nov. +353, mais pire flottant −1 029, protections testées toutes ruineuses ou déficitaires | **NE PAS déployer** |
| RISQUE-DÉFINI-V1 (XAUUSD) | Stop k×ATR, cible R×stop, 9 réglages | Choix figé k=2/R=1 : total +22,76 USD/224 trades ≈ espérance 0, 51ᵉ percentile du hasard | **Aucun avantage** |
| HORS ÉCHANTILLON jan-août 2026 | Les 2 familles, règles figées, Dukascopy | GRID +371 mais pire flottant −3 193 (−64 % de 5 000) ; RISQUE DÉFINI −1 409, négatif 8 mois/8 ; hasard 55ᵉ/49ᵉ percentile | **Avantage non démontré, grid trop dangereux** |
| PROGRAMME EDGE | 4 familles × 34 combos × 3 paires (préenregistré 702) | Collecte incomplète (35 paires-mois discontinus), moteur écrit, **jamais exécuté** ; segment test 2025-09-26→2026-08-31 jamais lu | **Non testé** (pas un résultat) |
| FADE USTECH (Moteur C) | Fade failed-auction + risk book | 0 signal exécutable en 1h et 15min : le filtre EMA200/50 annule 113/113 signaux survivants (autocontradiction de la règle) | **Pas assez de données (0 trade)** |
| R1 USTECH | Cassure range 30 min × tendance D1 | 694 trades : dev −0,042R, val −0,026R, test −0,094R (PF 0,78 à 2×), hasard 89ᵉ pct, challenge 0 % | **REJETÉE** (voir §2 : signal brut positif, tué par les coûts) |
| R2 USTECH | Creux RSI(2) → VWAP | 470 trades : test −0,320R, PF 0,31, hasard 30ᵉ pct | **REJETÉE** (cible ~0,2R contre stop −1R) |
| R3 USTECH | Momentum fin de séance | 295 trades : test −0,304R, PF 0,44, hasard 0,6ᵉ pct | **REJETÉE** (moins bien que le hasard) |

### Nombre total de tests (correction de multiplicité)
Compteur formel utilisé pour Bonferroni dans les campagnes
préenregistrées récentes : **109 instances** = 102 (EDGE, déclarées
mais jamais exécutées) + 4 (fade 1h/15min × 2 variantes) + 3 (R1/R2/R3).
Seuil appliqué : 0,05/109 ≈ 0,00046 — rien de positif ne s'en approche.
Les campagnes antérieures (MA-040→071, grilles, datation : centaines
de règles testées, ex. 140 + 48 règles de datation, 9 réglages de
risque défini, 280 variantes explorées au total sur le projet) ont
chacune appliqué leurs propres critères figés ; leurs résultats
négatifs sont conservés dans le registre (712 entrées, chaîne valide)
et ne sont pas ré-agrégés en un seul nombre, ce qui serait malhonnête.

## 2. R1 : décomposition signal vs coûts

R1 est la seule règle dont le **signal brut (avant tout coût) est
positif** — et les coûts le tuent intégralement :

| Période | n | Esp. brute (0 coût) | PF brut | 1× (3 bp) | 2× (6 bp) | 3× (9 bp) | Seuil de survie (coût aller-retour total) |
|---|---|---|---|---|---|---|---|
| Total 2022-2026 | 694 | **+0,068 R** | 1,177 | +0,009 | −0,050 | −0,110 | **≤ 3,4 bp** |
| Développement | 338 | +0,067 R | 1,168 | +0,013 | −0,042 | −0,096 | ≤ 3,7 bp |
| Validation | 185 | +0,104 R | 1,276 | +0,039 | −0,026 | −0,091 | ≤ 4,8 bp |
| **Test final** | 171 | +0,031 R | 1,087 | −0,031 | −0,094 | −0,156 | **≤ 1,5 bp** |
| 2026 seule | 95 | −0,011 R | 0,971 | −0,063 | −0,115 | −0,167 | négatif même sans coûts |

Lecture honnête :
- Les coûts à 2× prélèvent **−0,118 R par trade** (le stop moyen
  vaut 122 points sur un prix ~18 800, donc 6 bp ≈ 0,12 R) : c'est
  ~1,7× l'espérance brute totale. Le signal ne couvre même pas le
  niveau 1× sur le test final.
- R1 ne « survivrait » qu'avec un coût tout compris (spread +
  slippage + commission, aller-retour) **≤ 3,4 bp sur l'ensemble**,
  et **≤ 1,5 bp sur la période de test** — en dessous du seul spread
  plausible d'un CFD indice chez un broker retail, et 2026 est
  négative même à coût nul. Même à coût nul, le PF brut (1,18 total,
  1,09 test) resterait sous le critère figé PF ≥ 1,3, et le test au
  hasard a été calculé à 2× (89ᵉ pct < p90).
- **Conclusion : pas un edge exploitable.** Un signal brut faiblement
  positif existe peut-être, mais il est (a) insuffisant face au
  critère préenregistré, (b) en érosion (2026 négative), (c) non
  monétisable aux coûts réels connus. Aucune relance de R1 avec
  d'autres coûts ou paramètres ne sera faite : ce serait du réglage
  après coup. Seul un export MT5 de spreads réels USTECH permettrait
  de remplacer le modèle de coût prudent par des coûts mesurés —
  dans un **nouveau** préenregistrement, pas une réouverture.

## 3. Sources d'avantage restantes : testables ou non

### Testables avec nos données (prix/volume tick seulement, Dukascopy 2022-2026 + ticks HFM Kaggle 2026)
1. **Effets de calendrier/session non encore testés sous préenregistrement** : par ex. comportement autour de l'ouverture US, de la clôture, des expirations (vendredis d'options/OPEX), fins de mois/trimestre. Raison économique à écrire : flux de couverture et de rééquilibrage datés. Données : suffisantes (dates connues sans calendrier externe pour OPEX/fins de mois).
2. **Volatilité réalisée et sa structure** : clustering, ratio de variance, réponse asymétrique aux chocs (déjà partiellement exploré sur XAUUSD — familles closes à ne pas retester à l'identique ; sur USTECH, non testé). Raison : primes de risque de volatilité.
3. **Relations inter-marchés prix-seulement** : USTECH vs USA500 (à collecter), retard/lead-lag, écarts de momentum relatif. Raison : flux indiciels communs, arbitrage d'indice. Données : téléchargeables chez Dukascopy (même protocole).
4. **Microstructure approchée par bougies 1 min** : déséquilibre approximé par position de clôture dans le range et volume tick (pas de vrai carnet). Pouvoir prédictif faible attendu, déjà largement négatif sur XAUUSD (MA-071 : voie bid/ask fine fermée).
Chaque piste exige : raison économique écrite + préenregistrement
+ comptage dans la correction, comme R1-R3. Aucune ne sera lancée
sans cela.

### Non testables avec nos données
| Source | Pourquoi non | Ce qu'il faudrait |
|---|---|---|
| Flux d'ordres réel (carnet, agressivité acheteur/vendeur, trades signés) | Dukascopy ne fournit que bid/ask agrégé en bougies/ticks sans carnet ni sens des transactions | Feed niveau 2 / données CME (NQ futures : profondeur, tape signée), ex. Databento/Rithmic, budget données payant |
| News et calendrier économique (surprises, CPI/FOMC) | Aucun calendrier ni fil de news dans le projet (le filtre « news » actuel n'est que des fenêtres horaires fixes) | Calendrier daté à la minute avec valeurs attendu/réel (fournisseur type ForexFactory pro, Bloomberg, ou dataset Kaggle vérifié) + horodatage de publication |
| Options (skew, gamma, flux de hedging, put/call) | Aucune donnée d'options | Chaînes d'options NDX/QQQ historiques (ex. ORATS, CBOE DataShop, payant), open interest quotidien minimum |
| Positionnement (COT, ETF flows, dark pools) | Absent | Rapports COT CFTC (public, hebdomadaire), flux ETF publiés |
| Coûts réels d'exécution USTECH chez HFM | Spread/commission/swaps jamais fournis | **Export MT5 de l'utilisateur** (historique de trades USTECH avec spread/commission) — demandé, en attente |
| Réplication exacte du trader copié | Entrées non datables (démontré), sizing du compte maître inconnu, historique = 1 paire/1 période | Données listées au RAPPORT_ETAT §6 (trades+ticks 6-12 mois multi-paires, taille du compte maître, ratio de copie daté) |

## Conclusion du projet
Sur l'ensemble des campagnes : la mécanique d'un trader à grille a
été comprise et répliquée, mais jamais son déclenchement ; aucune
règle simple prix-seulement testée (grilles XAUUSD, risque défini,
fade, R1/R2/R3) n'a survécu aux frais, au hasard conditionné et au
test final. Le seul signal brut positif (R1) est sous le seuil de
coûts réaliste. **profitable_edge = False, partout.** La suite
rationnelle n'est pas un nouveau paramètre : c'est soit des données
nouvelles (export MT5, carnet CME, calendrier news), soit l'arrêt.
