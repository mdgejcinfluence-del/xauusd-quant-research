# REF-C — Specification maitre (point d entree unique)
Source de verite: ci_tools/ma023_backtest.py, fonction simulate(bars,'C')
(STEP=7.8, TARGET=3.7, plafond C=5, stop C=-60).
1. IDENTITE: REF-C, premier moteur officiel META ALPHA, reference
strategique principale depuis MA-027. Origine: retro-ingenierie de
TRADER_003 (MA-010 a MA-020) puis mecanique independante mesuree
(MA-021 a MA-026). Ce n est PAS une copie du bot reel.
2. OBJECTIF ECONOMIQUE: portage d inventaire contrarien — acheter un
repli (ou vendre un rebond) en attendant un retour partiel du prix.
3. ENTREE (ENTRY_LOGIC.md): a la cloture d une barre M1, fenetre
serveur 04h-19h (UTC+3 du 29/03 au 25/10/2026, UTC+2 sinon), panier
unique: ACHAT si ret30<=-15bp ET ret3>=0bp sur le mid; VENTE si
ret30>=+15bp ET ret3<=0bp. Execution au Ask (achat) / Bid (vente) de
la meme barre. Aucune autre condition.
4. RENFORCEMENT: si le mid s eloigne de 7,8bp ou plus contre la
position depuis le DERNIER prix d entree, ajout d une position au
prix executable, lot unitaire constant, au maximum 5 positions.
5. PRIX MOYEN: moyenne arithmetique simple des prix d entree
(lots egaux dans le moteur — ce n est pas le dimensionnement du bot
reel, proportionnel a son capital).
6. LIQUIDATION (EXIT_LOGIC.md): gain executable (Bid si long, Ask si
court) >= +3,7bp par rapport au prix moyen -> liquidation totale.
7. STOP PANIER: flottant calcule sur le MID par rapport au prix
moyen <= -60bp -> liquidation totale, evalue a chaque barre AVANT
le renforcement, prioritaire avec la cible (premier franchi).
8. ETATS: plat -> panier ouvert (1 a 5 positions) -> liquidation
(cible ou stop) ou censure (trou >10min / fin de serie: panier ouvert,
perte latente jamais comptee comme realisee). Apres liquidation,
nouvelle entree possible des la barre suivante.
9. COUTS: aucun dans le moteur; sensibilite mesuree separement
(slippage 0/0,5/1,5bp par position, MA-021/023). Spread reel inclus
via Bid/Ask des barres M1 (dernier tick minute).
10. RESULTATS HISTORIQUES (simulations, jamais rendement de compte):
mars-sept 2026: 4 045 paniers, +14 058bp, pire flottant -136bp,
7/7 mois positifs. Voir REPRODUCTION_REPORT.md.
11. LIMITES: decision sur clotures M1 (pas de tick intra-barre);
queue au-dela du stop possible en cas de saut; positions ouvertes
= latentes; pas de marge/capital modelises.
12. REPRODUCTION: partitions certifiees 341-348 (manifeste MA-021),
barres M1 par dernier tick, script ci-dessus; golden tests
ci_tools/ma027_golden_tests.py (5/5 PASS). Empreintes:
REFERENCE_HASHES.json.