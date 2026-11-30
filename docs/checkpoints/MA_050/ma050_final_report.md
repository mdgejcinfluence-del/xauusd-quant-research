# MA-050 — Conclusion Cas C: mecanique utile, aucun signal robuste trouve
Question posee: un signal d'entree proprietaire selectif existe-t-il
sur XAUUSDc, testable seul avant DCA? Reponse, sur 21 millions de
ticks HFM en execution bid/ask reelle, avec un protocole fige avant
resultats et une validation de novembre jamais touchee pendant la
recherche: non, pas dans les trois familles dirigees par les preuves
iroharo (excursion+rejet tick, meme famille filtree par le regime de
volatilite, cloture M1 extreme avec entree en debut de minute).
Toutes les configurations de la grille bornee sont perdantes des le
developpement (meilleure expectancy: -0,245 USD/trade), et la
validation confirme sans ambiguite (PF 0,19 a 0,68). Le module
Inventory DCA herite de MA-043 n'a donc pas ete branche: il aurait
seulement gere un inventaire alimente par un signal sans edge, ce
que le protocole interdisait a juste titre.
Lecture d'ensemble du programme: la mecanique de panier d'iroharo
est reelle et validee (MA-043), son trigger contient une composante
de retournement engage (MA-045), mais ni la selectivite du trader
source (MA-048) ni un retournement proprietaire equivalent
(MA-050) ne produisent d'edge executable hors echantillon sur
septembre-novembre 2026. Sur cette periode, apres une excursion,
la continuation bat le retournement immediat aux horizons testes.
Il reste deux voies honnetes, hors de cette mission: tester la
famille inverse (continuation apres excursion) comme hypothese
nouvelle pre-enregistree, ou obtenir davantage de donnees HFM tick
pour des regimes differents. Aucune rentabilite n'est annoncee;
aucune operation reelle n'a ete executee.