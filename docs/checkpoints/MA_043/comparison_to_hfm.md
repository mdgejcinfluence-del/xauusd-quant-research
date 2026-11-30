# Comparaison aux transactions reelles
STRUCTUREL: nombre moyen de positions/panier simule 2,06 vs reel
1,99; maximum 10 des deux cotes; espacements simules par
construction (3,28/3,13) vs mesures (3,06/3,02); edges de sortie
simules par construction vs mesures (1,64/1,44/0,32).
TEMPOREL (30 septembre, seule journee commune): la premiere
sequence reelle est un panier BUY T1 ouvert a 13:26 UTC accumulant
pendant la baisse; la simulation ouvre un panier BUY a 13:12 UTC,
dans la tolerance initiale de 15 minutes et dans le meme sens
(1 correspondance; les autres entrees simulees du jour n ont pas
de contrepartie reelle simple: le flux simule unique ne peut pas
reproduire les flux T separes).
PRIX: ecart absolu median entre prix d ouverture HFM et mid
Dukascopy contemporain (decalage serveur 3h): 0,97 USD, p90
2,44 USD — du meme ordre que l objectif de sortie des paniers
profonds (0,35 USD) et un tiers de la grille: la cotation proxy
est trop eloignee pour reproduire les executions HFM au niveau
des edges; les ticks HFM exacts seraient necessaires pour une
reproduction fine (conclusion explicite demandee par la mission).
ECONOMIQUE (normalise): esperance simulee -1,02 USD par unite de
lot et par panier septembre, contre une esperance releve positive
sur sa fenetre (compte copieur, fenetre differente et favorable):
aucune rentabilite n est annoncee; la difference tient au signal
initial estime, a la cotation proxy et a la periode.