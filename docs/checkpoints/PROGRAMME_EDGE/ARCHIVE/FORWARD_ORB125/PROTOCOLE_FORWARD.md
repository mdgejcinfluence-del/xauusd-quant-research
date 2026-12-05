# PROTOCOLE FORWARD DÉMO ORB-125 — 8 semaines, règles figées
But unique : tester l'EXÉCUTION et les COÛTS RÉELS. Pas l'avantage
(impossible en 40 trades : voir VERIF_127 §4). Démo uniquement,
aucun argent réel, aucun achat de challenge pendant le forward.

## Règles de trading (ORB-125 inchangée, SPEC_ORB_125.json)
USTECH (symbole CFD de la prop firm, ex. USATECH/NAS100 selon firme) ;
range 9h30-9h59 ET ; jour sauté si range > 1,5 % ; entrée à la
clôture de la première barre 1min après 10h00 ET au-delà du range ;
stop côté opposé ; sortie stop ou 15h59 ET ; 1 trade/jour.
Dimensionnement forward (exécution réelle, écart déclaré vs
backtest) : taille telle que la perte au stop = 0,5 % du solde —
le backtest dimensionnait sur la largeur du range ; la distance
réelle entrée→stop est utilisée ici car c'est ce que le compte vit.
Règlement simulé : cible +10 %, DD statique −6 %, pause −3 %/jour
(fermeture + pas de trade le lendemain), compteur tenu dans le journal.

## Mesures quotidiennes obligatoires (journal_forward.csv)
Pour chaque jour : range haut/bas, heure et prix d'entrée backtest
(référence calculée le soir même sur les mêmes données), prix
d'entrée réel MT5, prix de sortie réel, spread à l'entrée (points),
slippage entrée/sortie (prix réel − prix de référence), coût total
réel en bp = (spread + slippages + commission) / prix d'entrée,
R réel, écart de R vs R de référence, respect pause/DD (oui/non),
écart de nombre de trades (jours sans signal, jours sautés à tort).

## Critères fixés d'avance (jugés à la fin des 8 semaines, ~40 trades)
1. Coût réel moyen par trade ≤ 3 bp (au-delà, la sensibilité
   VERIF_127 §3 montre que le candidat s'effondre).
2. Écart moyen |R réel − R référence| ≤ 0,15 R et aucun écart
   individuel > 1 R inexpliqué.
3. Nombre de trades exécutés entre 80 % et 120 % du nombre de
   signaux de référence (ni trades inventés, ni signaux manqués
   en série).
4. Zéro dépassement de la pause −3 % et zéro journée à plus
   d'1 trade.
## Critère d'ARRÊT IMMÉDIAT (avant la fin si)
- coût réel moyen > 3 bp sur les 15 premiers trades, OU
- deux écarts d'exécution > 1 R inexpliqués, OU
- un dépassement de la pause −3 %.
Arrêt = candidat abandonné pour cette firme, consigné au registre.
Succès des 4 critères = éligible à une décision utilisateur
(achat éventuel = argent réel, hors protocole, décision de
l'utilisateur seul après relecture des règles officielles).

## EA : autorisé ou non, et exécution sans émulateur
- Autorisation : la plupart des firmes MT5 (dont The5ers) autorisent
  les EA sur leurs comptes, mais certaines interdisent les EA tiers
  ou le trading haute fréquence sur certains programmes : **à
  vérifier dans les règles officielles du programme visé AVANT le
  forward** (case à cocher du protocole, pas une hypothèse).
- Exécution : notre environnement ne peut pas faire tourner MT5
  (pas d'émulateur, pas de connexion broker — interdit par nos
  règles). L'EA tourne donc chez l'utilisateur : terminal MT5
  (Windows natif ou VPS Windows) connecté au compte DÉMO de la
  firme, graphique du symbole USTECH en M1, EA attaché, AutoTrading
  activé uniquement sur ce compte démo. Le code source MQL5 de la
  règle figée est fourni dans ce dossier (ORB125_EA.mq5) ; il
  journalise chaque décision dans un CSV local à comparer au
  journal de référence. Fuseau : l'EA convertit l'heure serveur
  en heure de New York (règle DST US codée, à vérifier le premier
  jour contre l'horloge de la salle des marchés).
- Alternative sans EA : exécution manuelle à 10h00 et 15h59 ET —
  possible (2 rendez-vous/jour) mais les écarts d'exécution
  mesurés incluront alors le facteur humain, ce qui est aussi une
  information valide pour le critère 2.
