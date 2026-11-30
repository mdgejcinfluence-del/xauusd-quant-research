# Experience A: entrees imposees, sorties aveugles (etape 4)
188 paniers rejoues en isolation (le moteur recoit open_first
et side du premier ticket; jamais close/profit — teste). Unite
commune: USD de prix par unite de 0,01 lot. Trader (reference
descriptive): expectancy +1,754/unite, win 96,3%, somme +329,7.
M0 sans gestion: +0,116/unite (win 94,7%, 8 hard stops) — a
entrees egales, ne rien gerer ne capte presque rien. M1
inventaire fige: +1,522/unite (win 99,5%, somme +286,2, soit
86% du trader), profondeur mediane 1 (moyenne 1,96, max 10),
1 seul hard stop, duree mediane 7,3 min contre 7,5 pour le
trader. Les deux moteurs sortent en TARGET dans 178-187 cas:
donnees les entrees du trader, le chemin post-entree offre
presque toujours la sortie au prix moyen.