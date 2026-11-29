# Reconciliation des unites — correction d une comparaison fautive
Unites: trade (une position fermee), panier/episode (groupe liquide
ensemble), journee, rendement mensuel (% de compte), somme de bp
(prix). La comparaison '2h24 contre 20min' de MA-031 melangeait des
unites: 2h24 est la duree MOYENNE PAR TRADE du fournisseur; le releve
suiveur donne 100,6min par trade (mediane 16,2min) — meme ordre de
grandeur, ecart explicable par l echelle et la periode. Les ~20min
de REF-C sont la duree MOYENNE PAR PANIER ferme. A unites egales
(paniers): duree mediane 7min des DEUX cotes (episodes du trader
reconstruits par clotures simultanees: ~173 groupes pour 172
episodes certifies); moyennes 39min (trader) contre 20min (REF-C):
les paniers du trader vivent plus longtemps EN MOYENNE, tires par
une queue de paniers longs (p90 par trade 419min), pas par le panier
typique. La conclusion MA-031 est corrigee: l ecart de duree existe
mais il est deux fois moindre et concentre dans la queue.