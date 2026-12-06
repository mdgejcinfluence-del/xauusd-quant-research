# FA002_POST_CONFIRMATION_MOVEMENT — mouvement après confirmation (sens fade, mesure)
Rappel : mouvement mesuré APRÈS la clôture de confirmation, entrée à
l'ouverture suivante, prix exécutables. Ce ne sont pas des trades.
## OOS (2025-01→2026-05), FA-A, mouvement net exécutable (bp, médiane [IC95])
| Horizon | n | Médiane | IC95 | Part > 0 |
|---|---|---|---|---|
| 5 min | 358 | −1,15 | [−1,84 ; −0,39] | 41,9 % |
| 15 min | 358 | −0,69 | [−2,21 ; +0,73] | 46,9 % |
| 30 min | 357 | −1,46 | [−3,31 ; +1,06] | 47,1 % |
| 60 min | 354 | −1,68 | [−4,86 ; +2,26] | 47,5 % |
| 120 min | 349 | **−3,88** | [−9,03 ; −0,76] | 43,6 % |
Le mouvement **brut** (mid, avant spread) à 120 min est lui-même négatif
en médiane OOS : **−1,86 bp**. Le fade perd donc avant même les coûts.
## Excursions (OOS, 120 min)
MFE médiane +20,3 bp, MAE médiane −22,5 bp : l'amplitude post-confirmation
existe des deux côtés, quasi symétrique — même leçon que VEX-004 et que le
comptage NQ cité en FA-001 : de l'amplitude, pas une direction.
Invalidation (clôture au-delà de l'extrême du sweep sous 24 barres) :
**50,8 %** des événements OOS — le « rejet confirmé » est réfuté une fois
sur deux dans les deux heures. Retour au-delà du niveau sous 120 min : 69 %.
Développement/validation (net120) : DEV −2,44 bp (n=979), VAL +0,50 bp
(n=144, IC incluant zéro) — aucune période ne montre un fade positif net.
## Témoins acceptés (même mesure fade)
OOS net120 médiane −4,22 bp (n=958) : fader un franchissement ACCEPTÉ
perd autant que fader un Failed Auction confirmé. La confirmation par
réintégration n'apporte donc **aucune information directionnelle
discriminante** par rapport au franchissement accepté sur XAUUSD, dans
cette définition. C'est le résultat central de FA-002.
