# RAPPORT FINAL VEX-004 — clôture de la recherche VEX
## Synthèse imposée (20 points)
1. Base documentaire : consolidée (KNOWLEDGE_BASE/, 15 catégories).
2. Connaissances indexées : 16 (KB-001→016), traçables.
3. Sources indépendantes : 8 au registre, dédupliquées (les variantes squeeze/BandWidth/ATR comptent une fois).
4. Publications scientifiques : corpus canonique VEX-001→003 (12+ références commentées).
5. Expériences pratiques exploitées : cas documentés VEX-003 (5 cas) + guides praticiens (niveau C assumé).
6. Méthodes comparées : 15 (catalogue) + comparaison empirique seuil/CUSUM dans l'étude.
7. Erreurs principales : F01-F15 (retard, horloge, seuils copiés, coûts, repainting, trous).
8. Solutions retenues (limites dans les bases) : désaisonnalisation walk-forward, RV+BV, seuil simple, percentiles, vetos qualité/exécution, UNKNOWN.
9. Données : 34 mois M1 bid/ask non contigus audités (1 196 640 lignes, empreintes au manifeste) ; fuseau non confirmé ; ticks non ré-inventoriés.
10. Étude d'événements : protocole figé AVANT calcul (registre 779, test n°130) ; exécutée conformément ; résultats dans event_study_results.json.
11. CUSUM vs seuil : seuil retenu (CUSUM ainsi paramétré : 4008 alarmes contre 1302, fausses alertes massives au sens du protocole, biais de délai déclaré).
12. Excursions : amplitude restante médiane 42 bp à 2 h (évaluation), stable 2021-2026 (25→52 bp) ; |mouvement| très inférieur : aller-retour dominant.
13. Coûts conditionnels : spread à l'alarme ~1,7-1,9 bp ; créneau 21h-23h dégradé (2,3-3,6 bp) ; hypothèse « spread explose en expansion » réfutée en médiane sur ces données ; slippage inconnu (scénarios étiquetés).
14. Stabilité/hors échantillon : critères figés Q1 et Q3 remplis pour le PHÉNOMÈNE ; preuve NON CONCLUANTE au sens fort (données déjà lues par le projet).
15. Duplication MA : information nouvelle sur la persistance post-détection ; AUCUNE réhabilitation des breakouts rejetés (MA_DUPLICATION_REVIEW).
16. Architecture finale : chaîne à vetos, seuil simple, direction absente par défaut (VEX_FINAL_ARCHITECTURE).
17. Modules indispensables : 13 sur 14 (tous sauf Direction).
18. Module facultatif : Direction (D10, valeur ajoutée non démontrée).
19. Incertitudes restantes : fuseau, calendrier d'annonces, slippage et spreads FTMO, corpus ticks, couche directionnelle.
20. VERDICT : **READY_WITH_DOCUMENTED_LIMITATIONS** — la conception technique définitive de VEX peut commencer ; le développement d'un moteur de production et toute prétention d'exploitation exigent encore : fuseau confirmé, forward de mesure sur l'instrument tradé, et (pour toute direction) une étude propre préenregistrée.
## Décisions techniques opposables au futur développeur
Voir VEX_IMPLEMENTATION_READINESS (7 règles) et la matrice
VEX_FAILURE_PREVENTION_MATRIX (P01-P10). Aucun paramètre absolu
en bp ne doit être hérité de cette étude ; seuls les scores
relatifs ont montré une stabilité inter-périodes.
La prochaine étape appartient au fondateur : autoriser la
conception technique définitive de VEX, ou clore le moteur 1.
Les moteurs 2 (Failed Auction) et 3 (Impulse Continuation) ne
commencent pas dans cette mission. Gemini : annexe documentée,
aucune intégration.
