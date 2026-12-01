# Intelligence des frais et seuil de rentabilite
Formules (convention moteur lot 0,01, prix en USD): PnL brut
d'un panier = 0,01 x somme des s.(px_sortie - p_entree); le
spread est paye reellement a chaque entree/sortie en bid/ask
dans le replay — ce n'est pas une hypothese. Profit net(f) =
PnL moteur - f x positions ponderees ouvertes, f = slippage
additionnel par position. Mouvement breakeven par unite pour
une friction f: f/0,01 USD de prix (f=0,01 -> 1,00 USD).
Commissions, swaps, marge HFM: non documentes dans toutes les
missions MA-040 a MA-061 — declares NON IDENTIFIABLES, jamais
inventes; le 'cout total' ci-dessus est donc un minorant du
cout reel, ce qui renforce les conclusions negatives.
Table dev (calculee avant le test, dans le run): classe haute
friction de rupture 0,0122 (3 952 paniers, +222); classe
moyenne 0,0057 (3 868, +39): a taille egale, la classe moyenne
absorbe deux fois moins de friction — c'est la donnee qui
pilote le budget, pas une opinion sur le marche.