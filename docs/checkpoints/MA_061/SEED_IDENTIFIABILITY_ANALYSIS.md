# Identifiabilite des seeds (Axes B et E)
Trois groupes: 59 v2-couverts, 44 ajoutes par DENSE, 85
toujours manques. Les ajoutes par DENSE sont les excursions
les plus profondes (distance EMA mediane -3,3) et les manques
restants les moins profondes (-1,9) avec le plus long delai
depuis le panier precedent (mediane 721 min contre 147-238):
apres densification, ce qui reste invisible ressemble aux
entrees les moins 'enfoncees' et les plus isolees.
Separabilite (candidats +-60 s d'un seed contre autres
candidats; 34 positifs dev / 29 test — echantillon faible,
intervalles larges): le groupe volatilite/spread est le seul
stable (AUC dev 0,770 / test 0,763; range_15m univarie 0,71):
les entrees du trader surviennent dans des contextes plus
volatils que nos candidats ordinaires. La structure de prix
s'effondre en test (0,68 -> 0,48), le temps aussi; le modele
complet passe de 0,81 a 0,68 (surapprentissage sur 34
positifs). Verdict statistique en trois temps: information
observable et stable = le contexte de volatilite; information
observable mais insuffisante = tout le reste (a taux de base
0,26%, un AUC de 0,76 donne une precision de l'ordre du
pourcent); information absente = l'instant exact de
declenchement. Nous ne declarons aucune impossibilite
generale: ce verdict vaut pour ces deux mois et ces variables.