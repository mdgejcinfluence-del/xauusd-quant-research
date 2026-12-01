# Analyse d'erreurs
Seeds manques: 129/188, domination du flux T3 (116) — le
trader entre majoritairement hors de nos familles d'occasions,
donc la cause premiere est la couverture de l'univers, avant
meme les features. Faux positifs: les selections imitation
sont a 99,5% des non-entrees trader (precision 0,5%) — mais
beaucoup sont engine_positive au sens par unite, ce qui dit
que 'resssembler au trader' et 'etre gerable par le moteur'
sont deux cibles presque independantes dans nos donnees.
Reponse aux quatre causes du mandat: (1) univers insuffisant
— oui, cause principale; (2) features non discriminantes —
oui pour l'imitation (AUC 0,68); (3) etat cache du trader —
hypothese restante la plus probable pour T3; (4) le moteur
demande d'autres entrees que le trader — partiellement vrai:
son outcome est positif presque partout en par-unite, donc sa
cible utile est 'eviter les queues', pas 'copier le trader'.