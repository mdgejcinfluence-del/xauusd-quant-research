# Backtest du moteur experimental (etapes F/G, bid/ask reel)
XAUUSDc Tick Reversal Inventory DCA Engine v1 (mecanique MA-043
gelee + trigger tick partiel, execution BUY@Ask/Bid, SELL@Bid/Ask,
grille 1 s issue des ticks, spread reel inclus, commission 0):
718 paniers, taille moyenne 1,69, 59 profonds, duree mediane
3,6 min. Developpement (sept.-oct.): +1,59 USD au lot 0,01,
PF 1,225, esperance +0,004 USD/panier. Validation (novembre,
parametres non ajustes): -7,64 USD, PF 0,527, esperance
-0,021 USD/panier; stress slippage 0,05 consigne dans
ENGINE_RESULTS.json. Lecture honnete: quasi-zero en developpement,
negatif en validation — aucun edge exploitable demontre, aucune
rentabilite annoncee. Deux mois de ticks ne prouvent aucune
robustesse long terme. Simulation de fonds: a l'esperance de
validation, tout capital normalise (1 000 a 20 000) decroit;
aucun tableau de croissance n'est presente car il serait trompeur.