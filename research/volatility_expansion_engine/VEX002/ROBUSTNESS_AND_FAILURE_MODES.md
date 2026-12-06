# ROBUSTESSE ET MODES D'ÉCHEC
| Risque | Mécanisme | Parade proposée |
|---|---|---|
| Look-ahead | Profil saisonnier ou percentile calculé avec le futur | Walk-forward strict, jour courant exclu des profils ; test de troncature (la méthode du projet : recalculer à données coupées doit donner les mêmes décisions passées) |
| Fuite par étiquetage | Détecteurs hors ligne (PELT) utilisés comme vérité pour entraîner un détecteur live trop optimiste | Les étiquettes hors ligne servent à évaluer, jamais comme entrées du détecteur |
| Surapprentissage | 15 méthodes x seuils x horizons = des centaines de configurations | Compteur consommé avant calcul, période de confirmation unique, critères de rejet écrits |
| Instabilité des paramètres | Le « meilleur » seuil change chaque année | Exiger un plateau de paramètres voisins acceptables, pas un pic |
| Faux régimes | Queues épaisses prises pour des ruptures | Estimateurs robustes + confirmation par persistance |
| Données manquantes | Trous pris pour du calme (compression fantôme) | Couche qualité avec veto ; état UNKNOWN |
| Spreads anormaux | Élargissement pris pour une expansion (F3) | Mesurer sur prix médian ; veto coût F10 |
| Dépendance à l'unité de temps | Résultat vrai en M5, faux en M1/H1 | Reproductibilité exigée sur au moins deux granularités dans l'étude |
| Dépendance à la période | Calibré sur l'or haussier 2020-2026 | Sous-périodes imposées dont une baissière/plate |
| Reproductibilité | Résultat dépendant d'un environnement | Code + données versionnés, journal déterministe, graine fixée pour tout tirage |
