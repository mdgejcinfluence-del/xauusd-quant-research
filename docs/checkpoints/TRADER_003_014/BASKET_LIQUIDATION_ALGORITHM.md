# Algorithme de liquidation
Liquidation totale et groupee (88% a la meme seconde) lorsque le prix
moyen pondere du panier atteint +3,7bp median (IQR 3,1-5,1) dans le sens
de la position; surveillance continue (secondes de cloture dispersees,
contrairement aux ouvertures). Aucune liquidation partielle structuree
detectee, aucun stop: la sortie de perte n'existe pas dans les regles
observees; un panier ne se ferme que par objectif ou par intervention
exterieure au releve (non observable).