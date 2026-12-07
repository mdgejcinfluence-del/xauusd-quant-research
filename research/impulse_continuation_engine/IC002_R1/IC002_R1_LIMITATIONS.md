# IC002_R1_LIMITATIONS — limites de la présente mission
- Audit d'exposition, pas de re-mesure : les parts d'événements exposés (7,2 % redémarrages, etc.) décrivent l'échantillon publié ; leurs performances propres n'ont pas été recalculées (interdiction de nouveau backtest) — toute affirmation sur leur contribution au −3,13 bp serait spéculative dans les deux sens.
- La définition « redémarrage » (gel ≥10 min avant la fenêtre) est une convention d'audit créée ici, étiquetée ; un autre seuil donnerait une autre part — l'ordre de grandeur et l'asymétrie impulsions/témoins (7,2 % contre 1,0 %) sont le fait robuste.
- L'exposition est mesurée sur les fenêtres reconstruites en M1 autour de detect_ts ; IC-002 travaillait en M5 segmenté : les recoupements sont cohérents mais non bit-à-bit.
- La classification META-001 est au niveau journée ; les effets intra-journée fins restent approximés par les parts de figées.
- Aucune conclusion de rentabilité, individuelle ou d'orchestration, n'est tirée ; la philosophie « le moteur n'a pas à être rentable seul » ne réhabilite pas un phénomène non démontré : elle déplace le critère, elle ne le supprime pas.
