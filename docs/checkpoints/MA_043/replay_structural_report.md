# Replay structurel (Mode A)
La reconstruction valide les formules du moteur sur les donnees
reelles: prix moyen pondere (les volumes d un meme panier sont
quasi constants, conformement a lot_mode=fixed_within_basket),
liquidations groupees par flux (clotures communes a l interieur
des paniers reconstruits), objectif decroissant avec la profondeur.
Ecarts au modele ideal: 4 renforcements non adverses (le prix
d entree suivant n est pas toujours plus defavorable: re-entries
apres micro-retour ou executions a prix voisin) et des espacements
disperses autour de la mediane (jusqu a 13 USD sur le panier reel
du 30 septembre). Le mecanisme est donc une grille approximative
a declenchement prix, pas une grille metronomique exacte.