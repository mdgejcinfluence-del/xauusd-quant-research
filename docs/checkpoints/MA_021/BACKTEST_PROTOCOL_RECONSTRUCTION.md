# Protocole du backtest — reconstruction fidele de V1
Regles gelees seq572 reprises sans modification (activation repli
30min <= -15bp + retournement 3min >= 0, fenetre serveur 04h-19h,
pas 7,8bp, objectif +3,7bp au prix moyen, max 14 positions, scenarios
A/B/C/D, glissements 0/0,5/1,5bp). Seul changement: la SOURCE des
barres (corpus certifie Kaggle au lieu des fragments Dukascopy), qui
etait la cause de l invalidite seq573 — les regles, parametres et
conventions (clotures M1, Bid/Ask, censure sur trous >10min conservee
par securite) sont identiques, via import direct des fonctions
simulate/resume du script d origine.