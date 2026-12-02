# ETAPE 0 — Audit des donnees (avant toute recherche de regles)

## 1. Ce que nous avons REELLEMENT (verifie fichier par fichier)
- Trades: rapport.htm du compte copieur 78109540: 397 transactions
  fermees, 2026-09-30 16:26:28 -> 2026-12-02 16:45:43 (heure
  serveur), XAUUSDc, P&L recalcule +8 125,49 = "Closed P/L"
  imprime. Extraction complete (voir RAPPORT_6_PARTIES.md).
- Ticks bid/ask HFM: 2026-09-24 10:00 -> 2026-11-30 11:03,
  21 142 571 ticks, 48 parquets journaliers (audit MA-048/071).
- Barres M1 XAUUSDc1.csv: 2026-09-23 -> 2026-11-30 (barres,
  pas des ticks: inutilisables pour un rejeu tick par tick).

## 2. Ce qui MANQUE par rapport au perimetre demande
- AUCUN trade d'avril a septembre: le compte suit le trader
  depuis le 24 septembre et le releve commence le 30 septembre.
  La performance "depuis avril" du trader n'est pas dans nos
  fichiers et ne peut pas etre analysee trade par trade.
- AUCUN tick avant le 24 septembre 2026.
- Le split demande (apprentissage avril-juillet, test
  aout-septembre) est donc IMPOSSIBLE avec ces donnees.
  Split de substitution propose, a valider avant l'etape 2:
  apprentissage = octobre 2026, test = novembre 2026, regles
  figees entre les deux. Limite honnete: novembre a deja ete
  lu par nos analyses precedentes; il sera "jamais vu" pour
  les regles nouvelles figees, pas vierge de maniere absolue.
- 23 trades des 1-2 decembre: AUCUNE donnee de marche (les
  ticks s'arretent le 30 novembre 11:03). Ils sont exclus des
  etapes "photo du marche" et du rejeu; conserves pour les
  statistiques de paniers.

## 3. Fuseaux horaires (mesures, pas supposes)
- Releve MT4 et ticks HFM: meme heure serveur broker.
  Alignement mesure (MA-048, 748 evenements): meilleur decalage
  +0 h, ecart temporel median 36 ms entre timestamps du releve
  et ticks correspondants. AUCUN decalage a appliquer entre
  ces deux fichiers.
- Heure serveur = UTC+3 pendant l'heure d'ete (jusqu'au
  2026-10-25), UTC+2 ensuite. Toute conversion en UTC doit
  appliquer ce changement; les heures citees dans nos rapports
  sont en heure serveur sauf mention contraire.
- Piege deja rencontre et corrige: les parquets portent des
  timestamps en microsecondes (pandas 3); conversion explicite
  en nanosecondes obligatoire avant tout calcul d'epoch
  (MA-059/060/068), sinon erreurs silencieuses d'un facteur 1000.
- Source externe Dukascopy (si jamais utilisee): UTC, decalage
  mesure de -3 h par rapport au serveur (MA-068). Non utilisee
  dans cette mission sans necessite.

## 4. Trous, doublons, coherence des ticks
- Audit journalier (tick_audit_by_day.csv, MA-071): doublons
  d'horodatage, spreads negatifs, bid nuls comptes par jour;
  aucune anomalie bloquante sur les fenetres d'entrees
  (188/188 fenetres pre-entree exploitables en MA-071).
- Trous: week-ends et fermetures nocturnes du marche; les
  moteurs precedents censurent tout trou > 10 minutes
  (convention conservee).
- Coherence bid/ask: spread median HFM 0,34-0,36 USD sur la
  periode; commissions et swaps du releve: 0,00 partout;
  SL/TP attaches: 0,00 partout (sorties par cloture de marche).

## 5. Verdict d'etape 0
Les donnees permettent: reconstitution complete des paniers
(etape 1), photo de marche pre-entree sur octobre-novembre,
recherche de regles avec groupe temoin, rejeu tick par tick
sur octobre-novembre. Elles ne permettent PAS: l'analyse des
trades d'avril-septembre du trader, ni un test sur une periode
totalement vierge, ni la connaissance des lots/capital du
compte maitre (copie proportionnelle: voir etape 1).
