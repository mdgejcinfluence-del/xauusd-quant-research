# RECONSTRUCTION FINALE DE TRADER_003
Le bot: EA MT4 de retour a la moyenne. Il surveille les clotures M1
entre 04h et 19h (serveur UTC+2), un seul panier a la fois. Il
s active contre un repli de 10 a 30 minutes lorsque le mouvement
court (3min) amorce un retournement — plus une condition
complementaire que 18 episodes alignes ne suffisent pas a isoler.
Il renforce a pas fixe de 7,8bp avec un lot constant proportionnel
au capital (double discretement le 2026-11-02), jusqu a 14
positions, sans aucun stop. Il liquide tout le panier a +3,7bp du
prix moyen pondere. Ses gains observes sont ceux d un ramasseur de
retours a la moyenne dans une periode favorable; son risque est une
derive prolongee qui transformerait ses paniers ouverts en perte
majeure, invisible dans un releve de clotures. Son edge economique
n est PAS demontre (Moteur I). Il manque, pour fermer le dossier:
une seconde fenetre tick alignee, ses positions ouvertes, et ses
lignes de balance.