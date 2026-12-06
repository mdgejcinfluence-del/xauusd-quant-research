# BILAN 30 MINUTES — recherche externe (2026-12-05)
Francais simple. Rien n'est invente: ce qui n'a pas ete fait est
ecrit 'non fait'.

| Compteur | Nombre |
|---|---|
| Recherches GitHub lancees (mots-cles) | 8 requetes + ecosystemes des 10 depots cites |
| Depots inventories (REPOSITORY_INVENTORY.csv) | 15 |
| Strategies/outils au registre (STRATEGY_REGISTRY.csv) | 12 |
| Depots clones et reellement inspectes (code lu) | 5 (funding-rate-arbitrage, pairs-trading-backtest-system, Market-Impact-Model, trading-ml-lab, quant-trading) + freqtrade en clone partiel |
| Kaggle | **0 acces: confirme bloque depuis l'environnement (HTTP 000)**; contournement possible par CI, non lance dans la fenetre |

## Familles les plus interessantes (par nouveaute reelle)
1. **Arbitrage de funding crypto (EXT-008)** — seul mecanisme a la
   fois nouveau pour META ALPHA, economiquement clair (paiements
   observables toutes les 8h) et delta-neutre par construction.
2. **Microstructure/imbalance (EXT-010)** — nouveau, mais exige des
   donnees que nos prix ne contiennent pas.
3. **Meta-labeling (EXT-011)** — methode transposable, resultats
   annonces non credibles en l'etat (Sharpe 7,28, seuils et heures
   selectionnes, donnees payantes).

## Reproductibles / besoins / rejets
| Categorie | Strategies |
|---|---|
| Reproductibles en l'etat | Aucune strategie de trading (les moteurs EXT-001 a 004 le sont, ce ne sont pas des strategies) |
| NEEDS_DATA | EXT-008 (funding), EXT-010 et EXT-005 (flux/carnet), EXT-012 (carnet) |
| INSUFFICIENT_EVIDENCE | EXT-011 (annonce non auditable) |
| DUPLICATE (deja refute chez nous) | EXT-006, EXT-007 (indicateurs classiques, ORB-like), EXT-009 (paires) |
| REJECTED sec | Aucun: les doublons sont classes DUPLICATE, pas supprimes du registre |

## Premiers resultats de tests
**Aucun backtest lance dans cette fenetre, delibérément**: les
candidates non-doublons exigent des donnees absentes, et tester les
doublons sur nos donnees deja lues violerait le protocole du projet
(compteur, preenregistrement, campagnes fermees). Le seul 'test'
effectue est l inspection de code et de securite (aucun code externe
execute; clones en lecture seule hors du depot).

## Prochaines experiences prioritaires
1. Acquerir (via CI, comme Dukascopy) un historique de funding rates
   multi-bourses (2-3 ans, toutes 8h) + frais publies; auditer les
   trous; ALORS seulement preenregistrer un test du mecanisme
   EXT-008 (delta-neutre, couts reels, hors echantillon chronologique).
2. Evaluer un dataset de flux signe (Kaggle via CI ou Databento) pour
   EXT-010: provenance, biais, couverture; sans cela, famille fermee
   'intraduisible en prix seuls'.
3. Si un jour une hypothese ML est preenregistree: utiliser la
   METHODE meta-labeling (EXT-011) comme protocole de filtrage, avec
   PurgedKFold, sur des donnees acquises — jamais ses resultats.

## Obstacles techniques
Acces reseau direct limite (Kaggle et bourses bloques en direct,
contournement CI a batir); donnees de funding et de carnet absentes
du corpus; licences a verifier depot par depot avant reutilisation
(VectorBT: licence non resolue par l API); aucun environnement
d execution de code externe n a ete ouvert (choix de securite).
