# Architecture reconstruite du bot
Systeme sequentiel a panier unique: aucun episode simultane sur 172.
Cycle: fenetre d'activite -> activation sur condition de marche ->
panier unique -> renforcements a pas fixe -> liquidation groupee ->
attente longue (mediane ~146min) avant le panier suivant. Pas de
martingale de taille (lot constant dans le panier). Decision d'entree
a la cloture de barre (voir empreinte temporelle), surveillance de
liquidation en continu. C'est un Expert Advisor MT4 classique a
parametres fixes, pas un systeme adaptatif.