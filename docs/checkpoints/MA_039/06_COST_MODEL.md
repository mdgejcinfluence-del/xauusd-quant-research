# Modele de couts
Central: spread inclus dans les prix Bid/Ask executes par le
moteur; commission 0 et swap 0 (observes nuls sur 374 trades
certifies, durees courtes) — non generalises aux detentions longues
inconnues. Stress predefini: slippage +1,5bp par position executee
(cout = 1,5/10000 x prix moyen x lot unitaire x n_positions).
Propriete verifiee par test: si couts > gain brut, le net est
negatif. Toutes les esperances publiees existent en version centrale
et en version stress; aucune variante n a besoin des couts pour
echouer: elles echouent deja en central.