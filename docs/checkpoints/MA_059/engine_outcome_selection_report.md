# Approche B: selection par outcome moteur — avec un avertissement comptable majeur
Surprise a expliquer avant tout chiffre: pris un a un, 99% des
24 897 candidats sont 'engine_positive' avec une expectancy de
+1,48 USD/unite. C'est un artefact de la normalisation par
unite: diviser par la profondeur masque que les pertes sont
proportionnelles a la profondeur. En convention MA-054 (PnL
total par cycle, lot 0,01), l'expectancy par candidat est de
+0,0016 USD — zero, comme MA-054 l'avait etabli. Retenir les
deux lectures ou aucune.
Dans ce cadre, le selecteur outcome (logistique) ameliore
reellement les queues sur le test: intersection imitation x
outcome = 1 843 selections, expectancy totale +0,0150/candidat
(contre +0,0003 pour tous), hard stops 8 (0,43%) contre 90
(0,82%), PF par unite 11,5. C'est un signal de selection
partiel et reel (il bat random meme frequence: hard stops
~47), mais petit en valeur absolue, mesure sur novembre deja
lu, avec des replays isoles qui se chevauchent: pas un
detecteur valide, une piste archivee.