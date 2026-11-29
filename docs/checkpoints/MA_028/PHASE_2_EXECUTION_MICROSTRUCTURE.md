# Phase 2 — Execution et comportement intra-barre
Separation verifiee dans le code: la decision utilise uniquement les
barres M1 cloturees jusqu a l instant courant (ret30/ret3 sur mid
cloture); l execution simulee prend le Bid/Ask de la barre de
decision. Ce que le moteur NE connait pas: l ordre intra-barre des
evenements. Si cible et stop sont touches dans la meme minute, le
moteur tranche a la cloture (gain executable puis stop sur mid) —
la sequence reelle intra-barre est AMBIGUE avec des barres M1 et
classe comme telle; les ticks existent dans les partitions mais
l agregation M1 du moteur les ecrase par construction. Sauts: le
stop s execute au premier prix de la barre de franchissement (pertes
realisees observees -60 a -139bp selon les paniers, voir Phase 3);
aucune execution partielle n est modelisee; la latence n est pas
modelisee (hypothese ideale assumee et etiquetee). Scenarios de
couts: slippage uniforme teste en MA-021/023 (positif a 1,5bp/pos);
latence et sauts restent des limites caracterisees, non resolues.