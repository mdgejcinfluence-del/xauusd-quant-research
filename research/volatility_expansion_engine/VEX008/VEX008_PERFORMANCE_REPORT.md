# PERFORMANCE
Côté Python (référence mesurée) : ~0,07 ms/barre après optimisation.
Côté MQL5 : conception incrémentale (une barre clôturée à la fois,
historiques bornés par créneau et fenêtre percentile) — le coût
par barre est dominé par le balayage de la liste du créneau du
jour (≤ ~100 entrées) et l'insertion triée des scores ; aucun
recalcul d'historique à chaque tick. Mesures chiffrées MQL5 : à
produire dans MT5 (non mesurées ici, donc non déclarées).
