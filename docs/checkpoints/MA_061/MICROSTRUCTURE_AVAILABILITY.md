# Disponibilite microstructure (Axe C)
Nos ticks sont des cotations (Bid/Ask horodates), pas des
transactions. Directement observable: spread et ses variations
(presque constant chez HFM: 0,34-0,36 — porteur faible),
rythme de cotation (updates/s; MA-048: 139 a 562 updates/60 s
selon les paniers), sequences de prix Bid/Ask, bounces/drops.
Approximable avec prudence: l'activite de marche par le rythme
de cotation (defendable comme proxy d'activite, pas comme
volume); une pression directionnelle par les changements
asymetriques Bid contre Ask (heuristique, jamais appelee
order flow). Absent et non approximable proprement:
agressivite des transactions, desequilibre acheteur/vendeur
reel, absorption, consommation de liquidite, profondeur —
deductibles seulement d'un flux de trades/carnet que nous
n'avons pas. Toute 'signature d'absorption' lue sur le seul
Bid/Ask serait une invention methodologique.