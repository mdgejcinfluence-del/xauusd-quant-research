# La strategie du trader, etape par etape — ce qui est prouve, ce qui ne l'est pas

## Etape 2 — Photo du marche a chaque seed (octobre, 89 seeds + temoins)
Les seeds arrivent apres un mouvement CONTRE le sens pris:
retour 15 min oriente median -5,19 USD (les temoins: 0,00);
AUC inversee de cette variable: 0,87 en octobre, 0,80 en
novembre — la signature "excursion puis entree inverse" est
reelle et stable. S'y ajoutent: ecart a la bande de Bollinger
oriente (AUC 0,75/0,77), vitesse du prix elevee (0,68/0,67),
position haute dans le range 4 h pour les ventes (0,63/0,59).
Le RSI seul est faible (0,56) et la regle classique "RSI en
survente >= 70" couvre 0% des seeds: l'hypothese RSI est
refutee. L'heure ne discrimine pas (0,45/0,54).

## Etape 3 — Regle d'entree: couvrante mais pas selective
L'arbre fige sur octobre (profondeur 3, regles dans
regle_arbre_octobre.txt) couvre 93,3% des seeds d'octobre et
92,1% de ceux de novembre, avec 5,6% puis 8,2% de fausses
entrees sur les temoins echantillonnes toutes les 15 minutes.
Mais evalue en continu (chaque minute), ce taux produit un
flot: voir etape 5. Les regles classiques testees: mouvement
de 15 min (56% des seeds de novembre mais 24,7% de fausses
entrees), rebond de range (19%/10,7%), apres cloture (34%/
11,8%). Aucune regle simple n'isole les seeds proprement:
le trader entre dans des etats de marche frequents, a des
moments que ces variables ne datent pas. Une premiere version
de l'arbre semblait parfaite (100%): c'etait une fuite (la
variable "panier deja ouvert" comptait le seed lui-meme);
elle a ete detectee, corrigee et les resultats remplaces —
la version corrigee est celle-ci.

## Etape 4 — Ajouts et sortie (appris sur octobre, du releve seul)
Ajouts: espacement median 3,28 USD (proche des 3,2 mesures
sur tout le releve), delai median 5,9 min entre ajouts, lot
constant dans le panier, plafond observe 10 positions.
Sortie: gain a la cloture globale, mesure par rapport au prix
moyen pondere du panier: 1 position +1,52 USD; 2-3 positions
+1,43; 4+ positions +0,86 (la cible par unite diminue quand le
panier s'enfonce: il sort des qu'il peut). Paniers longs
(>6 h, 6 paniers): jusqu'a 15,5 h et 10 positions, tous
gagnants a la fin sur cette fenetre (+18,66 a +913,95) — il
tient les paniers en difficulte sans stop visible jusqu'au
retour du prix. C'est exactement la ou vit le risque.

## Etape 5 — Validation novembre (regles figees, moteur tick reel)
Le robot (arbre d'entree + gestion apprise) ouvre 825 paniers
en novembre contre 89 vrais: il retrouve 55 des 89 paniers du
trader (62%, meme sens a +-15 min) mais en ouvre ~9 fois trop.
Son profit par panier-unite (+1,40 USD en moyenne) est du meme
ordre que celui du trader (+1,41 par unite de 0,01 lot sur ses
89 paniers de novembre), parce que la mecanique de panier
gagne sur presque tout etat d'excursion — pas parce qu'il
retrouve les memes moments. Stabilite: parametres +-20% ->
profit total de 1 070 a 1 235 (variation ~+-7%): stable en
profit, mais sur un ensemble d'entrees qui n'est pas le sien.
Verdict honnete: le robot reproduit la MECANIQUE, pas la
SELECTION. Novembre avait deja ete lu par nos analyses: ces
chiffres valident la procedure, pas une decouverte vierge.

## Etape 6 — Risque: la queue, chiffree
Avec la mecanique apprise (10 positions espacees de 3,28 USD,
lot 0,01 = 1 oz par position): si le prix continue contre le
panier de 20 USD apres le seed, perte flottante ~71 USD par
panier; de 50 USD: ~352 USD; de 100 USD: ~852 USD — par unite
de lot 0,01. Aux lots reels du copieur (0,06 a 0,19, soit x6 a
x19): une baisse adverse de 50 USD vaut ~2 100 a 6 700 USD de
perte flottante par panier, et deux paniers opposes peuvent
coexister. Sur un capital de 5 000 USD au lot copieur 0,06,
un seul panier pris dans une baisse de 50 USD absorbe ~42%
du capital en flottant; a 100 USD, le compte ne survit pas
sans stop. Le stop-out et la marge exacte HFM ne sont pas
dans nos fichiers (non identifiables): ces seuils sont des
calculs de mecanique, pas des parametres broker. Le pire
panier historique observe est gagnant (+18,66 apres 14,8 h):
l'echantillon ne contient AUCUNE perte de queue. Un +2000%
avec ~10% de drawdown affiche est compatible avec cette
mecanique tant que le prix finit par revenir; il ne dit pas
ce qui se passe le jour ou il ne revient pas.

## Formule de taille, et niveau de confiance
Taille: lot constant par panier chez le copieur, proportionnel
au capital du copieur; la formule du MAITRE (en % de son
capital) est NON IDENTIFIABLE depuis un compte copieur.
Confiance: MOYENNE sur la mecanique (ajouts, sortie, plafond:
mesures directes, reproduites en rejeu); FAIBLE sur le
declencheur exact du seed (signature d'excursion reelle mais
non selective: ~45% des entrees restent sans signature dans
toutes nos analyses precedentes, MA-059 a MA-071); NON
IDENTIFIABLE: sizing maitre, stop de catastrophe eventuel,
part de jugement manuel. Le robot doit tourner en DEMO;
rien ici ne justifie un argent reel.
