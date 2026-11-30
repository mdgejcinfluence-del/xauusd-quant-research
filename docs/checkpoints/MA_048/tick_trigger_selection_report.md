# Selection du trigger tick (etape E)
Trigger teste (regles explicables, parametres figes avant
validation): condition M1 de MA-045 a la bougie cloturee, puis
premier rebond tick >= 0,5 USD depuis l'extreme des 5 minutes
precedentes dans les 60 secondes, spread <= 0,45 USD.
Resultats: 1 496 signaux; recall 0,638 a +-15 min (erreur mediane
60 s) contre 0,628 et 118 s pour MA-045, mais avec 1 300 faux
signaux contre 506 (ratio 7,96 contre 3,21): la precision
temporelle s'ameliore, la selectivite se degrade. A +-60 s, le
recall tombe a 0,330. Aucun des objectifs cibles (ratio proche
de 1-1,75, reduction des faux superieure a MA-045) n'est atteint.
Statut: trigger tick PARTIEL — il ne leve pas la limite de
selectivite; la configuration livree est donc la variante
'partial', pas une validation.