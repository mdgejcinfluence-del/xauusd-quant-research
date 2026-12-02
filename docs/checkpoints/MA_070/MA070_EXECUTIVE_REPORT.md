# MA-070 — Verdict Cas C (dominant) + Cas B faible: les 85 entrees invisibles ont un profil, pas une signature
Reponses aux dix questions. (1) Pourquoi invisibles: parce
que nos familles traquent des excursions et des retournements
que ces entrees ne presentent pas — ce sont les entrees les
moins enfoncees, les moins volatiles (range_15m median 8,1
contre 10,5), les plus proches de leur moyenne (dist_ema
oriente -1,9 contre -2,9). (2) Signature commune mesurable:
un profil faible et stable — basse volatilite, faible
etirement, et surtout isolement temporel: delai median depuis
le panier precedent du meme flux 721 minutes contre 151
(AUC 0,59/0,64); modeles par famille: test 0,62-0,72. Aucune
variable n'atteint un niveau permettant de dater. (3)
Information deja disponible explicative: ce profil descriptif,
rien de plus; le temporel pur (heure/jour/session) est nul
(0,48-0,53). Attention artefact: dist_dense_s 'discrimine' a
0,87 parce qu'elle DEFInit les groupes — exclu comme
circulaire. (4) Informations manquantes reelles: microstructure
tick fine (jamais agregee alors que les parquets existent),
exogene horodate complet, et au-dela: DOM/flux d'ordres
(absents), sizing du maitre (impossible). (5) Bid/Ask agrege
en features M1: insuffisant, demontre desormais six fois
(MA-059 a MA-070). (6) Source a plus forte valeur: d'abord la
microstructure deja possedee (cout nul), ensuite seulement
des sources externes. (7) Detecteur raisonnable aujourd'hui:
non — et meme un classifieur invisible/detectable parfait ne
resoudrait pas le taux de base (precision 0,5% en MA-059).
(8) Prochaine experience: la reanalyse microstructure tick,
pre-criteree (voir proposition). (9) Voies a abandonner
definitivement: liste MA070_REJECTED_RESEARCH_PATHS.csv —
datations prix, densifications, confirmations, captures.
(10) Conditions avant tout nouveau moteur d'entree: une
signature survivant au dev/test ET a la precision au taux de
base, ou une donnee nouvelle; sinon, les protocoles
prospectifs restent la voie. Le probleme n'est plus de mieux
regarder les memes nombres: c'est qu'une partie de
l'information n'y est pas.