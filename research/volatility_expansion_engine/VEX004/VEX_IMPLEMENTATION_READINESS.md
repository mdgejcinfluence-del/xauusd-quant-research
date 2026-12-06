# PRÉPARATION À L'IMPLÉMENTATION (ce que le futur développeur devra respecter)
1. Barres clôturées uniquement ; aucune donnée d'unité supérieure sans décalage (tests d'acceptation : replay, rechargement, journal d'alertes horodatées — F08).
2. Confirmer le FUSEAU des données broker avant tout usage sessionnel en production (bloquant pour les vetos par créneau).
3. Scores relatifs uniquement (désaisonnalisé, percentiles) ; aucun seuil absolu en bp hérité de l'étude.
4. Journaliser chaque événement ET chaque refus avec cause ; le journal est le livrable scientifique.
5. Revalider sur l'instrument réellement tradé (FTMO MT5) en forward de mesure avant toute prétention d'exécution (P10).
6. Calendrier d'annonces : à acquérir/documenter avant d'activer toute affirmation sur la classe « annonce ».
7. Gemini (plus tard, après les 3 moteurs) : événementiel, gratuit plafonné, clé côté serveur, minimisation des données, repli prédéfini si quota épuisé — spécifié, non implémenté.
Prêt ne veut pas dire autorisé : la conception technique définitive et tout développement attendent la décision du fondateur.
