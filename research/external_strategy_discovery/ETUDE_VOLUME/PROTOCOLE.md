# ETUDE-VOLUME-001 — PROTOCOLE PRÉENREGISTRÉ (avant tout résultat)
Date : 2026-12-05. Registre projet : entrée PREREGISTRATION
consignée AVANT la collecte et AVANT tout examen comparatif.
Question EXCLUSIVE : le tick volume Dukascopy USTECH (nombre de
ticks par barre, agrégé) reproduit-il suffisamment le PROFIL
journalier du volume réel des futures Nasdaq (NQ) ?
Aucune stratégie développée. Aucun lien avec un test de trading.
EXT-013/014 restent en catégorie B quoi qu'il arrive tant que cette
étude n'est pas positive ; la catégorie A reste vide.

Note d'identifiant : la mission dit « EXT-015 » ; dans le registre
des stratégies, EXT-015 = moteur ExpertAdvisory (catégorie C) et
l'étude de volume est l'action rattachée à EXT-013/014. L'objectif
exclusif écrit dans la mission (comparer les volumes) fait foi :
cette étude porte l'identifiant ETUDE-VOLUME-001.

## Données
- Côté CFD : barres M1 USTECH Dukascopy déjà collectées par le
  projet (colonne vol = somme des tick volumes), période commune
  disponible avec la source futures.
- Côté futures réel : NQ (Nasdaq-100 futures, CME) via l'API
  graphique publique Yahoo Finance (NQ=F), barres 5 min avec
  volume, fenêtre maximale offerte (~60 jours). Collecte par CI
  GitHub Actions (réseau direct bloqué depuis l'environnement,
  comme déjà constaté). Si cette source échoue ou est jugée non
  fiable à l'inventaire (trous, volumes nuls), l'étude s'arrête au
  constat NEEDS_DATA documenté — aucune source de substitution
  choisie après coup.

## Comparaison (figée)
- Jours communs aux deux sources, séance régulière 9h30-16h00 ET.
- Pour chaque jour et chaque source : part de volume par HEURE
  de séance (6,5 heures -> parts en %), vecteur de profil du jour.
- Séparation : première moitié chronologique des jours communs =
  échantillon de description ; seconde moitié = échantillon de
  CONFIRMATION. Les seuils ci-dessous sont appliqués à la seule
  moitié de confirmation.
- Métriques (par jour, puis médiane sur la moitié de confirmation) :
  (i) corrélation de Pearson entre les deux vecteurs de parts
  horaires ; (ii) heure de pointe (part maximale) : accord exact
  ou à ±1 heure ; (iii) erreur absolue moyenne des parts (points).

## Seuils de verdict (figés avant collecte)
- SUFFISANT : médiane des corrélations journalières >= 0,80 ET
  heure de pointe à ±1 h dans >= 70 % des jours ET erreur absolue
  moyenne médiane <= 5 points.
- INSUFFISANT : médiane des corrélations < 0,50 (ou échec d'un des
  trois critères de plus de moitié).
- PARTIEL : entre les deux (usage éventuel limité aux profils
  grossiers, pas aux niveaux fins type POC/LVN).
- NEEDS_DATA : source futures inaccessible, < 15 jours communs,
  ou inventaire montrant des volumes futures non crédibles.
## Interdits
Aucune stratégie, aucun backtest de trading, aucun seuil ajusté
après lecture, aucune substitution de source après échec sans
nouvel amendement préenregistré. Données originales intactes.
