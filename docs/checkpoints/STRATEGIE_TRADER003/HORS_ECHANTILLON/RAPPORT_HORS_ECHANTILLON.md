# Hors echantillon janvier-aout 2026 — regles figees, verdict

## Point 1 — Audit (rappel)
Dukascopy XAUUSD tick bid/ask (pas HFM, pas le trader), prix
R1 = mid +/- spread HFM horaire median, grilles regenerees en
CI: secondes conformes au manifeste a 0,1-0,3% pres pour 5 mois
(ecarts de collecte Dukascopy entre deux telechargements,
23-24 jours/mois); aucun trade du trader janv-aout n'existe
dans nos fichiers (il trade depuis avril, nous n'avons que son
compte copieur a partir du 30/09).

## Point 2 — Par mois (lot 0,01; flottant en % de 5 000 USD)
Mois | grid paniers/profit | pire panier | pire flottant | RD trades/profit | pire trade
01 | 340 / +1 116,94 | -43,41 | -11,2% | 99 / -37,40 | -373,64
02 | 375 / +42,35 | -740,97 | -34,8% | 85 / -270,86 | -115,94
03 | 367 / -749,81 | -1 567,88 | -63,9% | 115 / -393,46 | -182,83
04 | 271 / +854,98 | -141,67 | -14,6% | 124 / -288,40 | -58,74
05 | 278 / +882,21 | -96,72 | -11,2% | 106 / -113,23 | -68,81
06 | 174 / -696,40 | -712,06 | -18,9% | 68 / -37,50 | -107,23
07 | 240 / -1 212,02 | -702,02 | -16,3% | 98 / -235,97 | -44,20
08 | 236 / +133,29 | -894,56 | -18,0% | 103 / -32,46 | -45,95
Total grid: 2 281 paniers, +371,55 USD, paniers perdants 0,9%
mais pire panier -1 567,88 et pire flottant -3 193,33 USD.
Total RD: 798 trades, -1 409,28 USD, reussite 46,5% — negatif
sur les 8 mois. Note RD: le pire trade (-373,64, 29/01) traverse
le stop dans un marche rapide: un stop ne garantit pas le prix.

## Point 3 — Regimes (classe a l'entree, retour 5 jours)
Grid: baissier +888,94 (760 paniers), range +842,74 (195),
haussier -2 079,65 (682), debuts de mois non classes +719,52
(dont le pire panier). Le grid souffre en regime HAUSSIER: ses
ventes sur repli dans une montee qui ne revient pas remplissent
les paniers jusqu'a l'age max. RD: negatif dans tous les
regimes (-75,92 a -663,19), aucun regime ne le sauve.

## Point 4 — Hasard conditionne (1 000 tirages, 8 mois)
Grid: tirages mediane +1,756/unite, moyenne +2,604, gagnants
99,2%. Algo: mediane +1,806 (55e percentile), moyenne +2,101
(INFERIEURE aux tirages), gagnants 99,1%. RD: tirages mediane
-0,71; algo mediane -5,81 (49e percentile), moyenne -1,77 contre
-0,59. Sur 8 mois supplementaires, l'entree n'est toujours pas
meilleure que le hasard conditionne — pour le grid elle est
meme legerement moins bonne en moyenne.

## Point 5 — Paniers perdants/longs (SIMULES, pas ceux du trader)
Ses vrais paniers janv-aout: invisibles (aucune donnee).
Paniers grid simules longs (>6 h): 57, dont 21 perdants. Les 5
pires paniers sont tous des paniers pleins (10 positions)
fermes a l'age max de 24 h: -1 567,88 (mars, flottant
-3 193,33), -894,56, -740,97, -712,06, -702,02. C'est la meme
signature qu'en octobre-novembre, en pire: sans retour du
prix, le panier plein absorbe la totalite du choc.

## Point 6 — Verdict selon le critere preenregistre (c6efa00a)
Avantage demontre? NON pour les deux familles: grid profit
total positif (+371,55) mais mediane au 55e percentile (< 75e)
et moyenne inferieure aux tirages; RD negatif (-1 409,28).
Grid trop dangereux? OUI, critere franchi deux fois: pire
flottant -3 193,33 USD au lot 0,01 (seuil -2 500) et pire
panier -1 567,88 (seuil -500). Au lot copieur 0,19, ce panier
vaudrait ~ -29 800 USD de perte realisee et ~ -60 700 USD de
flottant: aucun capital de l'ordre de 5 000-12 000 USD ne
survit a mars 2026 avec ce grid. Risque defini: risque par
trade borne en theorie mais traverse en marche rapide, et
esperance negative sur 8 mois: non demontre aussi.
Conclusion: sur 10 mois au total (janv-aout hors echantillon +
sept-nov d'apprentissage), les briques H4+excursion+mecanique
ne montrent aucun avantage d'entree sur le hasard conditionne,
et le grid sans stop est formellement dangereux. Aucune
reoptimisation faite. La seule famille qui reste defendable
en recherche est le risque defini (perte bornee), a esperance
non prouvee. Demo uniquement; argent reel: non.
