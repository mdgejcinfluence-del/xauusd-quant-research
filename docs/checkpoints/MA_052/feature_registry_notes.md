# Registre de features — notes
18 features definies dans feature_registry_design.csv (price
structure, volatilite, momentum, microstructure tick, session,
contexte multi-horizon, deux interactions simples). Regles
anti-fuite non negociables: (i) contexte M1 = bougies entierement
cloturees avant l'evenement (convention MA-045); (ii) ticks
strictement anterieurs a l'evenement; (iii) tout quantile de
regime est calcule sur le developpement et fige; (iv) le spread
est conserve comme controle mais son pouvoir discriminant est
quasi nul (constant a 0,34 USD) — l'inclure comme feature
principale serait du bruit; (v) chaque feature doit etre
calculable en direct avec les memes formules (parite train/live
testee). Cout dominant: les extremes glissants 5/15 min sur
grille 1 s, deja resolu en MA-050/051.