# BACKTEST FINAL 2026 — TRADER_003 RECONSTRUCTED CANDIDATE V1
## Verdict d ensemble: NON CONCLUANT — couverture insuffisante, candidat NON VALIDE

### Ce qui a ete execute (protocole gele seq572, corrections seq573)
Regles V1 figees avant le test (activation repli 30min <= -15bp +
retournement 3min, clotures M1, fenetre 04h-19h serveur, pas 7,8bp,
objectif +3,7bp au prix moyen, max 14 positions, aucun stop sauf
scenario C). Periode visee janvier-fevrier 2026 (jamais utilisee pour
construire les regles); Bid/Ask Dukascopy publics; paniers interrompus
par un trou de donnees > 10min censures comme latents, jamais portés
a travers les trous.

### Integrite des donnees (le point determinant)
Le flux public n a livre que 82 des 456 heures demandees sur la
fenetre compacte sequentielle (et 118/960 lors d un essai parallele
invalide, declare tel quel au seq573): 15 jours partiels entre le 5 et
le 23 janvier 2026. Le backtest porte donc sur des FRAGMENTS couverts,
pas sur une periode continue. Toute lecture annuelle est interdite.

### Resultats sur fragments (a titre descriptif uniquement)
Scenario A (reference): 104 paniers, 89 fermes, 15 censures; somme des
bp par panier +428,6 (dont latents), +125,6 apres glissement severe
de -1,5bp/position; DD flottant minimal observe sur fragments
-48,8bp (borne tronquee par les trous: la queue reelle n est pas
observable). Scenario B (sans renforcement): total negatif (-165,7bp),
ce qui suggere que les renforcements portent le mecanisme sur ces
fragments. Scenario C (plafonne): proche de A avec drawdown contenu.
Scenario D (sans filtre de retournement): proche de A — le filtre
3min n apporte rien de mesurable sur ces fragments.

### Pourquoi ce n est PAS une validation
(1) Les paniers fermes sont positifs par construction (sortie
uniquement sur objectif): le taux de reussite est une tautologie.
(2) La couverture est fragmentaire: les episodes longs et les derives
— le risque central du systeme — sont systematiquement coupes par les
trous. (3) La somme de bp par panier n est pas un rendement de compte.
(4) Une seule fenetre, un seul regime. Le candidat reproduit la FORME
du bot (frequence, geometrie, clotures) sans demontrer d avantage.

### Reponses aux quatre questions
1. Declenchement: oui, frequemment (≈7 paniers/jour couvert, plus que
le bot reel ≈3/jour: la regle candidate est moins selective que le
bot, conformement a la variable interne manquante). 2. Objectif:
atteint sur la majorite des paniers fermes dans les fragments.
3. Resultat net apres couts: positif sur fragments meme en scenario
de glissement severe, mais NON GENERALISABLE. 4. Risque maximal: non
mesurable sur fragments (queue tronquee); les simulations precedentes
sur corpus complet (p95 35-56bp, paniers ouverts a -93bp) restent la
reference de risque.

### Conclusion du Moteur I
CANDIDAT NON VALIDE. Aucun deploiement, aucune conclusion de
rentabilite. Pour un backtest recevable il faut une periode 2026
continue et certifiee (le corpus Drive 2020-2026 reste non recupere,
Mission 006) ou une fenetre Dukascopy dont la completude horaire est
verifiee avant simulation.