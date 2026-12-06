# PRÉVENTION DES ÉCHECS (matrice de conception obligatoire)
| Problème | Origine | Conséquence | Détection | Prévention |
|---|---|---|---|---|
| Fuite de futur (profil/HTF) | Calculs sur historique complet | Backtest brillant, live aveugle | Test de troncature; Bar Replay | Walk-forward strict; barres clôturées; tests d'acceptation F08 |
| Seuil universel copié | Pratique de place (1,5x ATR) | Faux signaux hors contexte | Taux d'alertes par période/créneau | Percentiles conditionnels par instrument |
| Saut pris pour régime | Pas de séparation BV | Entrée post-annonce au pire spread | Part de sauts élevée | Module Jump Classification + veto annonce |
| Expansion mature tradée | Pas de mesure du déjà-réalisé | Entrée en fin de mouvement | Score de maturité | Module Persistence/Maturity (8) |
| Coûts optimistes | Spread moyen annuel | Net négatif systématique | Distribution par état/créneau | Veto Execution Conditions; quantiles prudents étiquetés |
| Compression fantôme | Trous de flux = barres nulles | Fausse séquence compression→expansion | Drapeaux qualité | Veto Data Quality; UNKNOWN |
| Surajustement par filtres | Corrections après lecture | Performance historique non reproductible | Compteur de tests | Préenregistrement; valeur ajoutée prouvée par couche |
| Signaux répétés | Pas d'état | Surexposition | Journal (même événement, N alertes) | Machine à états + hysteresis + durée minimale |
| Dépendance période | Calibrage or haussier | Échec en régime plat/baissier | Sous-périodes imposées | Confirmation multi-régimes dans l'étude |
| Transposition futures→CFD | Données/exécution différentes | Calibration fausse | Écart forward broker | Revalidation sur l'instrument tradé (F13) |
Cette matrice est une référence de conception OBLIGATOIRE :
toute future décision VEX doit citer les lignes qu'elle affecte.
