# Machine a etats REF-C (fidèle au code)
ETATS: PLAT (aucun panier) -> PANIER_OUVERT (1 position) ->
PANIER_OUVERT (2 a 5 positions, renforcements) -> CLOTURE
(cible/stop) -> PLAT; ou PANIER_OUVERT -> CENSURE (trou/fin) etat
terminal de la simulation. Transitions: entree (signal + fenetre +
plat), renforcement (7,8bp adverses, <5 positions), liquidation
(cible ou stop), censure (trou>10min ou fin de serie). Aucun etat de
repos force apres cloture; aucun rearmement temporise; aucun etat
interne cache: la machine est entierement determinee par les prix
passes et l etat du panier. C est une difference documentee avec le
bot reel, dont l attente mediane de 146min suggere un etat interne
que REF-C ne possede pas.