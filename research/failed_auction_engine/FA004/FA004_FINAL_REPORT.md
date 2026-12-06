# FA004_FINAL_REPORT — acceptation temporelle échouée & revisite multi-jours
Protocole figé et hashé avant tout calcul (registre seq 803–804,
commit b200f4bd ; test de multiplicité n°134). Anti-fuite :
troncation 200/200, replay à hash identique, niveaux de veille
assertés. Le contrôle FA-002, redétecté par les règles de FA-004,
reproduit EXACTEMENT ses chiffres publiés — la comparaison est donc
à périmètre constant, sans témoin retouché.
## Axe principal — réfuté dans son sens
L'acceptation temporelle discrimine bien quelque chose, mais le
contraire de l'hypothèse : les tentatives sans construction au-delà
du niveau (B, 986 événements) sont invalidées plus souvent (59,5 %
contre 35,4 % sous 24 h) et leur fade est plus mauvais (−5,11 bp
net120 OOS contre −3,88 pour le contrôle FA-002 ; différence
−1,23 bp alors que le critère figé exigeait +2,0). Négatif aux cinq
horizons, dans les deux années OOS, dans chaque session. Q2, Q3,
Q4, Q5 : FAUX (Q1 fréquence : vrai).
## Axe secondaire — réfuté comme propriété distinctive
Les zones échouées sont revisitées à 75,1 % sous 6 jours — le
chiffre même de l'allégation praticienne — mais les zones acceptées
le sont à 86,9 % (différence −11,8 points, IC [−16,8 ; −6,7]).
La revisite est une propriété générique des zones récentes, pas la
signature d'un échec d'enchère. Critère secondaire : FAUX. Aucun
intérêt économique n'en est tiré (une revisite n'est pas un
mouvement directionnel).
## Application du critère de fermeture (figé au préenregistrement)
Q2 faux ET critère secondaire faux → la cartographie préenregistrée
impose la fermeture, sans branche descriptive à conserver (la
revisite n'a rien de distinctif). Après FA-002 (réintégration),
FA-004 ferme l'acceptation temporelle et la revisite : la famille
Failed Auction, dans toutes les définitions causales que nos
données permettent d'opérationnaliser (FA-A, FA-B, FA-C, revisite),
a été mesurée et n'a produit aucune information directionnelle ou
distinctive exploitable. Multiplier maintenant définitions, seuils
ou horizons serait du data snooping — le protocole l'interdit et
ce rapport s'y tient.
## VERDICT : FAMILY_CLOSED
Au sens du mandat : la famille Failed Auction est fermée pour les
définitions étudiées. Il n'y aura ni FA-005 de conception, ni
moteur — non par découragement, mais parce que le critère de
fermeture écrit AVANT les résultats vient de se déclencher, et
qu'un programme qui ne ferme jamais ses familles ne mesure rien.
Les résultats négatifs (FA-002, FA-004) restent intacts et
opposables à toute réouverture future, qui devra démontrer une
information réellement nouvelle (données d'ordres réelles, par
exemple) plutôt qu'une reformulation. VEX demeure le seul moteur
validé ; le candidat Event Reaction de M2-001 reste, lui, une voie
ouverte distincte — sur décision du fondateur, pas automatiquement.
profitable_edge = False. Démo uniquement. Aucun EA, aucun ordre.
