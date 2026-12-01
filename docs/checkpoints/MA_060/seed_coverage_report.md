# Les 188 seeds: couverts contre manques (Axe A)
59 couverts (+-60 s, meme cote), 129 manques; taux stable par
periode (dev 32,0%, test 30,8%). Le fait central: le candidat
le plus proche d'un seed manque est a 129 s en mediane (max
446 s) — les occasions existent autour, mais decalees de 1 a
3 minutes, et l'offset n'est pas systematique (mediane +11 s,
45,7% avant). Les medianes de contexte des deux groupes sont
presque identiques (distance EMA orientee -2,6 contre -2,3;
retour 15 min oriente -5,9 contre -5,5; ranges comparables):
couverts et manques vivent dans le meme regime d'excursion
contraire; ils different par le micro-timing, pas par l'etat.
Les couverts sont apportes surtout par S3 (39) et BURST (14),
S1 presque jamais (6). Classification descriptive des manques:
(1) entrees en etat d'excursion persistant sans evenement
frais a +-60 s; (2) entrees decalees de 1-3 min apres
l'evenement declencheur; (3) un residu sans candidat a moins
de 3 minutes. Aucune cause n'est pretendue au-dela.