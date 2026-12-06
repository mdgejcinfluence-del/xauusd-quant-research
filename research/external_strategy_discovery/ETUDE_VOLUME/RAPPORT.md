# ETUDE-VOLUME-001 — RAPPORT (protocole préenregistré, registre 773)
Question exclusive : le tick volume Dukascopy USTECH reproduit-il
le profil journalier du volume réel des futures Nasdaq (NQ) ?
Aucune stratégie testée. Catégorie A inchangée : vide.

## Données (inventaires joints)
- Futures réel : NQ=F via API Yahoo (collecte CI, run 47626378220) :
  13 300 barres 5 min, 2026-09-27 → 2026-12-04, 60 jours, volume
  nul 0,33 % — source jugée crédible à l'inventaire.
- CFD : barres M1 USTECH Dukascopy du projet (sept.-déc. 2026),
  colonne vol = tick volume.
- Jours communs en séance 9h30-16h00 ET : **40 jours**
  (2026-09-28 → 2026-12-04). Séparation figée : 20 jours de
  description, 20 jours de confirmation (seuils sur la confirmation).

## Résultats (seuils du protocole, écrits avant collecte)
| Métrique (confirmation, 20 j) | Seuil SUFFISANT | Mesuré | Critère |
|---|---|---|---|
| Corrélation médiane des parts horaires | ≥ 0,80 | **0,601** | ÉCHEC |
| Heure de pointe à ±1 h | ≥ 70 % | 95,0 % | OK |
| Erreur absolue médiane des parts | ≤ 5 pts | 3,77 pts | OK |
À titre descriptif, la première moitié donne une corrélation
médiane de 0,354 seulement : le lien est instable dans le temps.

## Verdict selon les seuils figés : **PARTIEL**
Traduction honnête : le tick volume Dukascopy retrouve la FORME
grossière de la journée (les heures de pointe sont les mêmes à
95 %), mais la corrélation des profils (0,60 en confirmation,
0,35 en description) est très en dessous du niveau exigé (0,80)
pour reconstruire des niveaux fins de type POC/Value Area/LVN —
exactement ce dont EXT-013/014 aurait besoin. Selon le protocole,
PARTIEL autorise au plus des usages grossiers (pondérer une heure
de la journée), pas un profil de volume exploitable en niveaux.

## Conséquences (sans sauver artificiellement EXT-013/014)
- EXT-013/014 restent en **catégorie B** ; la voie « tick volume
  CFD comme substitut du volume futures » est **fermée pour les
  niveaux fins** par ce résultat.
- Il ne reste pour ces stratégies que la voie données futures
  réelles (payantes type Databento/CME, ou QuantConnect) — décision
  d'achat de données qui n'appartient pas à cette étude.
- Aucun backtest de stratégie n'a été lancé ; aucun seuil n'a été
  ajusté après lecture ; la catégorie A reste vide.
Fichiers : PROTOCOLE.md, inventaire_nq.json, NQ_yahoo_5m.csv,
comparaison_journaliere.csv (40 jours, métriques jour par jour),
resultats.json, ci_tools/collect_nq_yahoo.py.
