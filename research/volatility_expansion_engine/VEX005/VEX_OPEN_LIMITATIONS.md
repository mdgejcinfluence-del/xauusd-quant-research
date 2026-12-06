# LIMITATIONS OUVERTES (héritées, isolées, non bloquantes pour l'implémentation v1)
L1. 34 mois non contigus de données de recherche (pas de continuité 2021-2026).
L2. Fuseau horaire des données non confirmé → tout créneau est relatif à cfg.clock, à confirmer par déploiement.
L3. Slippage FTMO non mesuré → déclaré SLIPPAGE_NOT_MODELLED, jamais inventé.
L4. Spreads FTMO non relevés → quantiles broker à mesurer en phase 4.
L5. Aucune preuve directionnelle → module 10 désactivé par défaut.
L6. Délai du seuil nul par construction dans l'étude → la comparaison des délais reste à mesurer contre une référence indépendante.
L7. Corpus ticks 685 M non ré-inventorié → BV/RV restent sur barres M5 en v1.
L8. Calendrier d'annonces absent → la classe JUMP ne nomme aucun événement.
L9. Preuve de l'étude NON CONCLUANTE au sens fort (données déjà lues par le projet) → l'implémentation v1 est un instrument de mesure journalisé, pas un système validé pour exploiter.
Chaque limitation est rattachée au module qu'elle contraint et à
la phase du plan qui peut la lever (VEX_IMPLEMENTATION_PLAN).
