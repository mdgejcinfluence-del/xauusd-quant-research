# ER001_KNOWN_ERRORS_AND_BIASES — erreurs connues des systèmes « news » et protections requises
| Erreur | Mécanisme de falsification | Protection à intégrer |
|---|---|---|
| Timestamp de publication approximatif | L'événement est décalé : on « prédit » le spike déjà passé | Calendrier à la minute, source officielle, vérification croisée |
| Fuseau/DST | 8h30 ET ≠ heure fixe en UTC/enregistrée | Conversion America/New_York avec DST, tests sur jours de bascule |
| Calendrier erroné ou incomplet | Événements manqués/doublés, simultanéités ignorées | Registre d'événements versionné, règle figée pour les simultanés |
| Données révisées | On attribue au marché une valeur qu'il n'a pas vue | Première publication uniquement ; millésimes ALFRED |
| Fuite de consensus | Consensus « historique » reconstruit après coup | Source datée ex ante ou renoncement déclaré au consensus |
| Déjà intégré (priced in) | Pas de surprise → pas de réaction, comptée comme échec du signal | Variable surprise obligatoire ou événement classé « sans surprise » |
| Positionnement pré-annonce | Le mouvement précède la publication (dérive pré-event) | Fenêtre pré-événement mesurée et publiée, pas ignorée |
| Spread/slippage du spike | Le brut « gagnant » est inexécutable | Mesure depuis la fin de digestion, spreads réels des deux côtés, scénarios étiquetés |
| Vide de liquidité / gaps | Clôtures M5 qui sautent la zone d'entrée | Règles d'exclusion figées, événements exclus comptés |
| Différences de broker | Le flux CFD n'est pas le futures | Conclusions limitées au flux mesuré, jamais extrapolées au COMEX |
| Multiplicité (types × horizons × signes) | Une grille d'annonces « qui marche » par hasard | Une famille primaire, compteur consommé, stabilité par type exigée |
| Chevauchement d'annonces | Deux causes pour un effet | Événement composite ou exclusion figée |
