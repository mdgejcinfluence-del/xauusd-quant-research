# MA-051 — Protocole (fige avant resultats, seq644)
Hypothese: apres excursion, la continuation bat le retournement
(observation MA-050). Familles bornees: C1 breakout acceptance
(N=15 min, buffer 0,25, acceptation 5 s; variante N=5/0,10/3 s),
C2 pullback continuation apres breakout (attente <=120 s,
tolerance 0,25, reprise 0,25), C3 cloture M1 extreme + continuation
dans les 10 premieres secondes (buffer 0,10), C4 expansion de
volatilite (range 5 min >= quantile dev 70, momentum 30 s >= 0,5 USD).
Sorties: grille TP {0,8;1,2;1,6;2,0;3,0} x SL memes valeurs x
timeout {5;15} min, choix par expectancy de developpement
(trades >= 100), validation de novembre lue une fois.
Passage: PF validation > 1,10, expectancy > 0, concentration
journaliere <= 40%. Couche B directionnelle seulement si passage.
