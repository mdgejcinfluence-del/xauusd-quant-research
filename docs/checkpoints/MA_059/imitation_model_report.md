# Approche A: imitation de TRADER_003
63 candidats positifs (meme cote a +-60 s d'un seed) sur
24 897. Logistique: AUC test 0,68, precision 0,5% pour un taux
de base de 0,26% (x2), recall 52% au prix de 3 106 selections
sur 11 027 candidats de test. Arbre profondeur 3: AUC 0,57.
L'imitation capte une ressemblance faible, pas une signature:
a ce niveau de precision, selectionner 'comme le trader'
revient a selectionner presque au hasard parmi nos familles.
Confirme MA-048 avec des labels propres et un univers large:
les entrees du trader dependent d'un etat non present dans
ces features (ou dans nos familles d'occasions).