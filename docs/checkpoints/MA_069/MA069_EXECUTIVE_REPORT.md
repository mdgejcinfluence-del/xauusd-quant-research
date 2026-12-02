# MA-069 — Autopsie de l'ecart TRADER_003 / META ALPHA: l'avantage est dans la rencontre entre ses entrees et sa mecanique; ses entrees restent invisibles pour nous
Pourquoi le trader gagne-t-il la ou nous perdons? La
decomposition est chiffree et elle tranche. Sur ses propres
entrees, notre moteur gele rejoue +1,522 USD par unite contre
+1,754 pour le trader observe: notre gestion reconstruite
(grille ~3 USD, renforcement, sortie au prix moyen) capte 86%
de son avantage par unite. Sur nos propres entrees, la meme
gestion produit a peu pres zero (+0,0003 par candidat avant
selection; negatif sur 2026 reconstruit). Et sur ses entrees
sans aucune gestion, le resultat tombe a +0,116 par unite.
L'avantage n'est donc ni 'les entrees seules' ni 'la gestion
seule': c'est leur interaction — il entre a des moments ou sa
mecanique de panier (qui respire, renforce et sort au prix
moyen) transforme le mouvement suivant en profit. Ce que nous
ne savons pas faire: choisir ces moments. 85 de ses 188
entrees (45%) n'ont aucun declencheur detectable dans nos
features bid/ask (MA-061: la structure de prix ne transfere
pas hors echantillon, AUC 0,68->0,48), et ce sont les entrees
les moins 'enfoncees': il n'attend pas les excursions que nos
familles traquent. Les renforcements gagnants ne sont pas le
secret: positifs sur novembre HFM (+14 USD A6-A5), ils sont
negatifs ou nuls sur la plupart des mois 2026 reconstruits
(-31 en septembre reconstruit, -15 en mai): un amplificateur
de regime, pas une source. L'exposition? Le +2 373,34% du
profil et ses mois a +133% ne sont pas convertibles en
grandeurs comparables: capital, depots, retraits, levier et
sizing du maitre sont non identifiables (compte copieur en
copie proportionnelle); nos +7 323,59 USC de copieur sont des
dollars d'un autre compte. La reconstruction externe (corr
0,58) suffit a refuter la persistance de notre avantage, pas
a expliquer le sien. Ce que nous avons compris: sa mecanique
(86% rejouee) et le fait que la selection relative fonctionne
(A5 protege relativement partout). Ce qui reste invisible: le
declencheur de 45% de ses entrees et tout son dimensionnement.
Prochaine experience justifiee: pas un nouveau detecteur sur
les memes deux mois — les protocoles prospectifs scelles
(MA-064/MA-067) et, si elle apparait, une source d'information
 reellement nouvelle. Ne pas demander l'historique prive du
trader; ne pas inventer son declencheur.