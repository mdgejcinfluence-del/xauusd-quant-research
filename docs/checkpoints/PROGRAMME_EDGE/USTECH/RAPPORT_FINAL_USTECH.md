# USTECH-FADE (Moteur C du fichier joint) — RAPPORT FINAL

Spec figée `b46e7222` (registre 706), déviations déclarées : collecte
Dukascopy directe impossible depuis la sandbox (TLS coupé) → runners
CI, même source ; ticks horaires trop lents sous throttling (0 mois
en 1 h 43) → bougies 1 min natives Dukascopy (mêmes ticks agrégés par
la source, volume tick inclus), exécution en 1 min.

## Données (avant tout test)
12 mois complets 2025-09 → 2026-08, 465 120 barres 1 min mid,
**zéro trou** (jours de semaine hors fériés US) après réparation
ciblée des 26 jours initialement manquants. Aucune interpolation.

## Étape 1 — comptage des signaux (avant tout résultat)
Diagnostic par étages, variante fichier 2,0× (la 1,0× est un
sous-ensemble strict) :

| Étage | 1h (W=10) | 15min (W=40, bascule annoncée) |
|---|---|---|
| Barres en fenêtre RTH valide | 1 260 | 5 778 |
| Extension au-delà IB/prior | 363 | 1 512 |
| Cascade > 3×ATR(14) | 189 | 1 193 |
| Épuisement volume OU rejet | 64 | 1 171 |
| Retour initial | 21 | 388 |
| Acceptation close vs [i−3] | **0** | 176 |
| Après gate régime + filtre news | — | 113 |
| Après filtre EMA200/50 (§5.5) | — | **0** |

**Signaux retenus : 0 en 1h, 0 en 15 min, pour les deux variantes.**
Cause identifiée : après une cascade > 3×ATR contre le sens du
trade, le prix est pratiquement toujours sous EMA200 *et* sous
EMA50 (long) — symétrique en short. L'exception de la règle (« sauf
si close > EMA50 ») ne peut donc jamais s'appliquer : **le filtre
de tendance du fichier annule le moteur de fade qu'il est censé
protéger.** En 1h, l'acceptation seule suffit déjà à tout annuler.

## Étapes 2–4
Non exécutables : 0 trade. PF, espérance, hasard conditionné et
simulateur de challenge n'ont aucun sens sur zéro observation et
n'ont pas été fabriqués. Contexte seulement (pas un test) :
buy & hold USTECH sur la période : **+25,9 %** (mid RTH).

## Verdict (critère figé, aucun assouplissement)
**PAS ASSEZ DE DONNÉES — 0 trade < seuil de 100.** La stratégie
telle qu'écrite ne produit aucun signal exécutable sur 12 mois
complets. Relâcher le filtre EMA ou l'acceptation après coup serait
exactement la réoptimisation interdite : non fait. Si l'auteur veut
une version « filtre EMA en taille réduite plutôt qu'en interdiction »
(ou acceptation séquentielle sur barres distinctes), ce sera un
**nouveau** préenregistrement avec ses propres règles figées.
Démo uniquement ; aucun modèle validé.
