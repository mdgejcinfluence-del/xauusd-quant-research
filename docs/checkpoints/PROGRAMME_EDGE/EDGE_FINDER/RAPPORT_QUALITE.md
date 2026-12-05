# PANEL-C1 — RAPPORT QUALITÉ (étape a : aucun signal calculé)
Amendement 1 inscrit avant calcul (registre 759). Ce rapport précède
le test principal, qui n'est PAS lancé.

## Blocage réseau (point d, rapporté tel quel avant contournement)
Le téléchargement direct depuis l'environnement a échoué :
`curl` vers datafeed.dukascopy.com et freeserv.dukascopy.com →
aucun en-tête, code HTTP 000 (TLS coupé hors hôtes autorisés, comme
déjà constaté dans ce projet). Contournement utilisé ensuite, et
écrit ici : collecte via GitHub Actions (méthode éprouvée du
projet), sondes avec 6 tentatives, présence = fichier réellement
décompressé avec >100 enregistrements (jamais de conclusion sur un
code HTTP seul : 503 et 404 sont indiscernables).

## Méthode
Sonde `ci_tools/panel_quality.py` : pour chaque instrument, années
témoins 2007/2012/2017/2022, 2 jours par mois (7 et 21), fichier
BID_candles_min_1.bi5. 36 fichiers d'inventaire reçus sur 40 ;
4 jobs encore en cours au moment du rapport (UK100-2007, FRA40-2007,
AUS200-2007, AUS200-2012 : marqués « non confirmé », pas « absent »).

## Mois présents (sur 12, années témoins)
| Instrument | 2007 | 2012 | 2017 | 2022 | Lecture |
|---|---|---|---|---|---|
| GBPUSD | 12 | 12 | 12 | 12 | historique profond confirmé |
| AUDUSD | 12 | 12 | 12 | 12 | idem |
| USDCAD | 12 | 12 | 12 | 12 | idem |
| USDCHF | 12 | 12 | 12 | 12 | idem |
| NZDUSD | 12 | 12 | 12 | 12 | idem |
| XAGUSD | 12 | 12 | 12 | 11 | 1 mois 2022 non confirmé à revérifier |
| JPN225 | **0** | 12 | 12 | 12 | début postérieur à 2007 (ou code historique différent) |
| UK100 | en cours | 12 | 12 | 12 | ancre 2007 en attente |
| FRA40 | en cours | 12 | 12 | 12 | ancre 2007 en attente |
| AUS200 | en cours | en cours | 12 | 12 | ancres anciennes en attente |

## Porte qualité (≥15 ans) — évaluation provisoire
- FX majeures (5) + XAGUSD : ancres pleines 2007→2022 → ≥15 ans
  très probables ; la continuité mois par mois sera prouvée par
  l'inventaire complet pendant le téléchargement (chaque mois
  téléchargé est journalisé ; tout trou devra être expliqué).
- Indices (JPN225, UK100, FRA40, AUS200) : ancres pleines dès 2012 ;
  si le début réel est 2012, l'historique atteint ~15 ans en 2026 —
  **limite** : le premier mois réel sera lu à l'inventaire complet
  et tout indice débutant après 2011 échouera la porte (compté dans
  la règle « minimum 8 marchés », sans substitution).
- Aucun calcul de signal n'a été fait sur ces données.

## Fuseaux et clôtures (point c, convention d'exécution déclarée)
- FX (et XAGUSD) : barres D1 construites depuis le M1, **clôture à
  17h00 New York** : le jour de séance = date de New York, clôture =
  dernière barre avant 17h00 ET (conversion UTC→America/New_York
  avec DST codée, comme l'outil data.py).
- Indices : séance cash locale — JPN225 : Tokyo (JST, pas de DST) ;
  UK100 : Londres (GMT/BST) ; FRA40 : Paris (CET/CEST) ; AUS200 :
  Sydney (AEST/AEDT, DST inversé). Jour de séance = date locale,
  clôture = dernière barre de la séance locale.
- Panel : chaque marché contribue son rendement quotidien daté par
  sa séance ; l'alignement du panel se fait sur l'union des dates
  (un marché sans séance un jour donné ne contribue pas ce jour-là,
  poids renormalisés — cohérent avec la pondération inverse-vol
  60 j de l'amendement 1, calculée sur le passé seul).

## Prochaine étape (seulement après votre vu)
Téléchargement D1 complet des marchés retenus avec inventaire mois
par mois, découpe 60/20/20 figée, puis **une seule lecture** du
segment recherche pour la question principale (test n°128).
Si moins de 8 marchés passent la porte : verdict INSUFFISANT, arrêt.
