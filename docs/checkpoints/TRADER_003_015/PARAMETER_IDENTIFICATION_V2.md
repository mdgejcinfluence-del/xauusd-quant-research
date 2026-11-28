# Fiche parametrique v2
| Element | Resultat | Type |
| Type | EA MT4 retour a la moyenne, grille fixe, panier unique | IDENTIFIE |
| Timeframe | activation M1 (cloture de barre), gestion tick | MESURE |
| Activation | repli contraire, seuil inconnu | INCONNUE (seuil) |
| Direction | contraire au mouvement 15min | INFERENCE n=7 |
| Fenetre | 04h-19h serveur UTC+2 | MESUREE |
| Attente | conditionnelle, mediane 146min, sans timer | MESUREE |
| Volumes | proportionnel au compte + bascule 2026-11-02 | MESUREES |
| Taille | lot=f(compte), pas 0,01, constant par panier | ETAYEE |
| Renforcement | pas fixe 7,8bp, max 14 | MESURE |
| Liquidation | +3,7bp prix moyen, groupee | MESUREE |
| Risque | queue non bornee, pas de stop | MESURE |
| Edge | NON VALIDE (Moteur I) | REFUSE en l'etat |