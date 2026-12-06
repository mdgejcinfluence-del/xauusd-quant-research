# IC001_DATA_AUDIT — audit des données existantes (réutilisation, aucun achat)
Réutilise l'audit FA-002 (même corpus, vérifié) :
- 34 fichiers mensuels XAUUSD M1 bid/ask, 1 196 640 lignes, mois
  2021-01→2026-05 non contigus ; 239 328 barres M5 reconstruites.
- Fuseau horaire NON confirmé (heure enregistrée) ; barres figées
  24–43 %/mois (artefact corpus discontinu) ; aucun calcul trans-trou
  > 10 min (règle héritée) ; spread M1 médian 1,5–2,5 bp, p90 jusqu'à
  10 bp — coûts donc MESURABLES barre par barre, entrée et sortie.
- Tick corpus du projet : non mobilisable pour le flux signé (pas
  d'agresseur, pas de carnet) ; tick volume CFD = PARTIEL déclaré,
  exclu des définitions (FA-001/ETUDE-VOLUME).
Mesurable pour IC : déplacement, efficacité, vitesse, persistance des
rendements, tenue post-impulsion, spread au moment de la détection,
mouvement restant net bid/ask aux horizons figés, étiquettes de session
en heure enregistrée, étiquette « spread dégradé » à défaut de calendrier.
Non mesurable : order flow signé, imbalance carnet, absorption réelle,
slippage broker (scénarios étiquetés seulement), part exacte des
annonces (pas de calendrier fiable dans le dépôt — limitation héritée
de FA-002, toujours ouverte).
Verdict d'audit : données suffisantes pour une étude d'événements
prix/spread d'IC ; insuffisantes pour toute définition fondée sur le
flux d'ordres. Ce n'est pas BLOCKED_BY_DATA_LIMITATIONS pour la
question prix — c'est un périmètre.
