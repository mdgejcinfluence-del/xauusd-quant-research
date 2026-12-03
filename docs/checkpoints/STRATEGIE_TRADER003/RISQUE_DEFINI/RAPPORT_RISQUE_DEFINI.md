# RISQUE DEFINI V1 — trade unique, stop ATR, aucun ajout

Regles: sens H4, excursion 30 min >= 4 USD, 1 trade a la fois,
stop = k x ATR M15, objectif = R x stop, moteur tick 5 s.

## Point 1 — Octobre choisit, novembre teste (fige)
Les 9 combinaisons (k = 1/1,5/2 ; R = 1/2/3) sont TOUTES
negatives sur octobre, de -22,18 a -289,11 USD au lot 0,01.
Choix fige par la regle preenregistree (meilleur octobre):
k = 2, R = 1: octobre 115 trades, -22,18 USD, reussite 48,7%,
pire perte -26,52. Novembre sans modification: 109 trades,
+44,94 USD, reussite 51,4%, pire perte -41,28, drawdown de la
courbe -39,7% d'un capital de 5 000 USD au lot 0,10 (-4,0% au
lot 0,01). Total oct+nov: +22,76 USD au lot 0,01 en 224 trades:
zero economique, pile ou face (50,0% de gagnants).
1 000 tirages aleatoires conditionnes (meme etat, stop/
objectif choisis): mediane -7,37 USD, moyenne -0,76, gagnants
49,0%. L'algo: mediane +3,19, moyenne +0,10, gagnants 50,0%,
mediane au 51e percentile des tirages. L'entree excursion+H4
en trade unique ne bat pas le hasard conditionne.

## Point 2 — Contre le grid, meme capital (5 000 USD, oct+nov)
Risque defini: pire perte par trade BORNEE par le stop:
-41,28 USD au lot 0,01 (-412,80 au lot 0,10, soit -8,3% du
capital); probabilite de ruine bootstrap: 0% au lot 0,01,
7,5% au lot 0,10; profit au lot 0,10: +227,60 USD (+4,6%).
Grid (ALGO V1, chiffres scelles): plafond 6 seul +991,90 USD
mais pire flottant -149% du capital et ruine 64%; coupe -10%:
-4 683,80 USD, ruine 60,5%; lot reduit 0,04: +5 788,41 USD a
son lot mais pire flottant -87,5% et ruine 6,7%.
Comparaison nette: le risque defini est le seul dont la pire
perte est connue d'avance et petite (-41 contre -679 USD au
lot 0,01 pour un panier grid); en echange, il ne gagne rien
sur cette fenetre (+23 USD en 2 mois au lot 0,01, octobre
negatif pour les 9 reglages). Le grid "gagne" en esperance
brute dans ce regime mais avec une queue capable de tuer le
compte. Ni l'un ni l'autre n'est un systeme deployable ici.

## Point 3 — 43 jours suffisent-ils? Non.
Nous avons ~43 jours de trading (24/09-30/11 pour les ticks,
oct+nov pour l'apprentissage/test), 224 trades pour cette
famille, un seul regime (baissier tendanciel), une seule paire.
Ca suffit pour rejeter ce qui echoue fort (le grid sans stop,
la coupe simple, et ici: constater qu'aucun reglage stop/
objectif n'est positif sur le mois d'apprentissage). Ca ne
suffit pas pour conclure qu'un reglage proche de zero
(+23 USD, 50% de gagnants, octobre negatif/novembre positif)
a une esperance reelle: l'intervalle de confiance contient
zero et du negatif. Ce qu'il faut de plus: 6-12 mois de ticks
supplementaires couvrant range et tendance haussiere, au
moins une deuxieme paire liquide pour verifier que H4+
excursion n'est pas un artefact XAUUSD de l'automne 2026, et
un forward test demo de 4-8 semaines sans toucher aux
parametres. Decision: on garde la famille risque defini comme
base saine (perte bornee), on ne l'optimise plus sur ces
43 jours — tout reglage "trouve" ici serait du sur-ajustement.
Demo uniquement; aucun argent reel.
