# Moteur de budget de friction (A5): architecture et comportement mesure
Regle preenregistree: MODE1 si rupture dev de classe >= 0,01
(allocation A3 normale); MODE2 si 0,005-0,01 (w x 0,5, aucun
ajout); MODE3 si < 0,005 (refus compte zero). Sur novembre:
haute = MODE1, moyenne = MODE2. Effet mesure: A5 (sans aucun
ajout) atteint une friction de rupture de 0,0140 — superieure
a A4 (0,0119) qui pourtant ajoute — avec un PF de 3,69 et un
PnL net a 0,01 USD/position de +44,70 (le meilleur des cinq
politiques). Le moteur sait donc desengager la ou l'avantage
par position est mince au lieu de grossir pour compenser:
exactement le comportement demande. Limite: le budget agit
par classe entiere; une version par candidat exigerait une
esperance individuelle calibree que nous n'avons pas (MA-063:
probabilites non calibrees en monnaie).