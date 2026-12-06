# LIMITATIONS VEX-009
- Parité ligne à ligne MQL5 non exécutée (environnement sans MT5) :
  mécanisme court fourni (VexParityTest + comparaison ici).
- L'indicateur corrigé ([REPLAY]/[LIVE]) doit être recompilé chez
  l'utilisateur pour remplacer la version testée à l'étape A.
- Les événements MQL5 observés portent sur l'historique du broker
  de l'utilisateur (2020, fuseau et spreads broker inconnus ici) :
  aucune comparaison chiffrée avec le corpus du dépôt n'est valide.
- UNKNOWN à 38 % sur le corpus (dataset discontinu) ; paramètres
  TO_CALIBRATE inchangés ; aucun forward de mesure encore réalisé.
