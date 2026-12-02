# Analyse factuelle du rapport d'execution (compte copieur 78109540, XAUUSDc)
Source unique: rapport.htm joint (MT4 Detailed Statement). Aucune
hypothese d'indicateur. Tous les chiffres ci-dessous sont extraits
ou calcules depuis les tickets du fichier (trades_extraits.csv,
paniers_reconstruits.csv, seeds.csv, operations_balance.csv).

## 1. Extraction et completude
397 transactions fermees extraites (lignes a 14 colonnes buy/sell,
aucune ligne illisible; le total recalcule, 8 125,49, egale au
"Closed P/L: 8 125.49" imprime par le rapport — extraction
complete et coherente). Periode des trades: 2026-09-30 16:26:28
a 2026-12-02 16:45:43 (heure serveur du rapport). Symbole unique:
xauusdc. BUY 189, SELL 208. P&L net total: +8 125,49 (devise du
compte). Commissions: 0,00 sur les 397 lignes. Swaps: 0,00.
S/L et T/P: 0,00 sur les 397 lignes — aucun stop ni objectif
attache n'est visible dans ce rapport; les sorties sont donc
executees par cloture de marche, pas par ordres pendantes
enregistres. Operations de balance: 18, dont depots +11 673,04
et sorties/frais -2 569,32 — le solde du compte a ete alimente
pendant la periode; tout pourcentage de performance du compte
depend de ces flux et n'est pas comparable a un P&L de strategie.
Anomalies: aucune ligne manquante detectee; les tickets sont
continus dans la section fermee; le rapport inclut aussi des
trades de decembre (23 trades, +801,90) posterieurs aux releves
precedents.

## 2. Reconstruction des paniers (cycles)
Regle appliquee: meme sens, chaines chevauchantes (une position
ouverte avant la cloture maximale du panier en cours appartient
au meme panier). 191 paniers: profondeurs 1 (105), 2 (40), 3 (19),
4 (10), 5 (5), 6 (2), 7 (5), 8 (3), 9 (1), 10 (1) — plafond
observe: 10 positions. Paliers: ecart de prix median 3,2 USD
entre ajouts consecutifs; delai median 5,1 minutes entre ajouts.
Tailles: lot quasi constant a l'interieur d'un panier (progression
croissante ou constante dans 84 paniers multi sur 86); le lot
unitaire du COPIEUR croit avec le temps (0,06 en septembre-octobre
jusqu'a 0,18-0,19 en decembre), parallelement aux depots — c'est
la proportionnalite de copie sur un compte qui grossit, pas une
information sur le sizing du compte maitre. Duree mediane d'un
panier: 7,2 minutes (mais queue longue: le panier n°0 dure ~15 h).
P&L net par panier: voir section 4.

## 3. Le seed (premiere entree de chaque panier)
191 seeds. Distribution horaire (heure serveur): activite de
04 h a 19 h, sans heure dominante (8 a 19 seeds par heure).
Minutes: diffuses — 20,9% des seeds tombent sur une minute
multiple de 5, soit le niveau du hasard (20%); aucune signature
"ouverture de bougie" fixe n'est presente dans les timestamps.
Secondes: non concluantes (les seuils precedents n'ont montre
aucun ancrage). Jours: jeudi 54, mardi 47, vendredi 42, mercredi
35, lundi 13 (la periode commence un mercredi et les week-ends
sont absents: prudence sur le lundi). Alternance de sens: le
seed change de sens dans 63 cas sur 190 (33%) — les sequences
de meme sens dominent, coherent avec des flux directionnels
persistants plutot qu'une alternance mecanique. Cooldown entre
cloture du panier precedent et seed suivant: mediane ~157
minutes a l'echelle globale (les paniers se chevauchant entre
sens, ce chiffre melange attente reelle et activite parallele:
il ne prouve pas de regle de cooldown). Distance en PRIX du seed
par rapport au marche: NON calculable depuis ce seul fichier —
elle exige le flux de cotations (section 5).

## 4. Mecanique de sortie et edge economique
Sortie: dans 96,5% des paniers multi-positions, toutes les
positions ferment dans la meme seconde (ecart median 0 s) au
meme prix de cloture — signature d'une cloture globale du panier
declenchee lorsque le prix atteint un niveau calcule sur le prix
moyen pondere des entrees (le gain par panier est alors le meme
"edge" de sortie pour toutes les positions du panier). Aucune
cloture partielle sequentielle n'est observee. Resultats par
profondeur (P&L net moyen par panier): 1 pos +23,97 (105 paniers,
100% gagnants); 2 pos +43,64; 3 pos +70,12; 4 pos +47,50; 5 pos
+28,16; 7 pos +200,64 (mais le seul panier perdant de
l'echantillon, -6,57, est un 7 positions). Au total: 190 paniers
gagnants sur 191 (99,5%), pire panier -6,57, meilleur +913,95.
Gain median par panier rapporte a 0,01 lot: 1,46 USD.
D'ou vient l'esperance, mathematiquement: (i) un taux de
reussite des paniers de 99,5% — la sortie au prix moyen ne se
declenche que lorsque le panier entier est repasse en profit,
donc les pertes ne se realisent presque jamais *dans cette
fenetre*; (ii) des ajouts espaces (~3,2 USD) qui abaissent le
prix moyen a portee du marche; (iii) le risque n'a pas disparu:
il est concentre dans la queue — un panier peut accumuler 10
positions pendant ~15 h; sur une fenetre ou le prix ne revient
pas, la perte serait mecaniquement de l'ordre de l'ecart cumule
x le volume total. L'echantillon ne contient qu'un seul panier
perdant (-6,57): il ne permet pas d'estimer la perte extreme.
C'est un profil "petits gains quasi certains, perte rare non
observee", pas une preuve d'absence de risque.

## 5. Prouve par le rapport vs invisible sans les cotations
PROUVE par les seuls chiffres du rapport: 397 trades et leur
P&L exact; 191 paniers a cloture globale simultanee; plafond de
10 positions; espacement median des ajouts ~3,2 USD et ~5,1 min;
lot copieur constant par panier et croissant avec le solde;
aucun SL/TP attache; commissions et swaps nuls sur ce compte;
activite 04 h-19 h; taux de reussite des paniers 99,5% sur la
fenetre. INVISIBLE sans croisement avec les ticks Bid/Ask HFM:
la condition de prix/volatilite au moment exact de chaque seed
(le declencheur); la profondeur adverse maximale atteinte par
chaque panier avant sa sortie (le vrai risque encouru); si un
stop de catastrophe existe cote maitre (invisible ici car
jamais touche ou gere hors rapport); les lots et le sizing du
compte MAITRE (le copieur est proportionnel: 0,06-0,19 lot ici
ne dit pas les lots source); la part du resultat due au marche
de septembre-decembre 2026 plutot qu'a une loi generale.

## 6. Specification algorithmique (regles confirmees / a croiser)
CONFIRME (reproductible tel quel): SI aucune position ouverte
dans un sens ET [declencheur — voir ci-dessous] ALORS ouvrir le
seed au lot unitaire courant. SI position ouverte ET prix
ecarte d'environ 3,2 USD (mediane observee; distribution a
mesurer) contre la derniere entree ET delai >= ~5 min ALORS
ajouter une position au meme lot, jusqu'a 10 positions maximum.
SI le prix courant atteint le niveau de sortie du prix moyen
pondere du panier (gain cible par panier de l'ordre de 1,5 USD
par 0,01 lot en mediane) ALORS cloturer toutes les positions du
panier simultanement. Aucun SL/TP attache observe.
A CROISER AVEC LES TICKS avant toute implementation: le
declencheur du seed (inconnu a ce stade: nos missions precedentes
ont montre qu'une partie des seeds suit des excursions de prix,
mais qu'environ 45% restent sans signature dans les prix
disponibles); la tolerance adverse maximale (un eventuel stop
de catastrophe n'est pas observable ici); la regle exacte
d'espacement (mediane 3,2 USD mais dispersion a quantifier);
le lot maitre et le ratio de copie. Toute regle presentee
au-dela de ces lignes serait une invention, pas une lecture du
rapport.
