# RAPPORT ANTI-FUITE
Mécanismes : profil saisonnier construit uniquement sur les jours
précédents (test unitaire : à la date J, seules les observations
< J comptent) ; percentiles sur fenêtre passée uniquement ; barres
traitées chronologiquement, aucune lecture avant clôture dans le
contrat d'entrée. Test de troncature exécuté : exécuter le moteur
sur les données coupées à la barre 1200 reproduit exactement les
1 200 premiers états du run complet. Test replay vs bloc : le
moteur est séquentiel par construction (état porté barre par barre).
Aucune fuite détectée sur la suite de tests.
