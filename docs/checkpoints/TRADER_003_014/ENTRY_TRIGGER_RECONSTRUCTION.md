# Declencheur d'entree — reconstruction
Empreinte nouvelle: 62/374 ouvertures exactement a la seconde :00 et 23
a :01 (contre ~6 attendues par seconde sous uniformite): le bot decide
sur CLOTURE DE BARRE (probablement M1), pas en tick continu. Combine au
signe aligne (activation contraire apres repli/rebond de 15min, n=7),
l'architecture probable est: a chaque cloture de barre, evaluation d'une
condition de repli; si satisfaite et aucun panier ouvert et dans la
fenetre horaire, ouverture. Le seuil exact reste non identifie (n aligne
faible); aucune valeur inventee.