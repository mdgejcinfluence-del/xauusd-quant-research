# Precision au taux de base reel (seuil Youden dev, jamais re-ajuste)
Experience prioritaire E2 (invisibles contre temoins), test:
36 invisibles contre 597 temoins (taux de base 5,7% dans
cette population deja filtree par les heures de trading).
Au seuil dev: 235 alertes, precision 6,4%, rappel 41,7% —
autrement dit 15 vraies alertes pour 220 fausses, soit de
l'ordre de 8 alertes par jour dont 93,6% de bruit, pour une
precision a peine superieure au taux de base (6,4% contre
5,7%). En population reelle non filtree (toutes les minutes
de marche), la precision s'effondrerait encore. Baselines:
frequence de cotation AUC 0,43, spread median 0,47: le modele
complet (0,549) ne fait guere mieux qu'elles. Aucune
precision 'equilibree' n'est presentee: ces chiffres sont
les chiffres operationnels, et ils sont insuffisants.