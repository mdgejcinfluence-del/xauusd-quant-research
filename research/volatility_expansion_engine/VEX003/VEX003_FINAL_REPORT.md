# RAPPORT FINAL VEX-003 — ce que nous savons maintenant
## Réponses aux 20 questions de la mission
1. Les expansions naissent de trois mécanismes mêlés : retour de diffusion après compression, sauts d'information, et horloge (sessions/annonces) — les confondre est la source d'échec n°1.
2. Derrière « expansion » : graduelle, saut, ouverture de session, illiquidité, mature, cascade de stops (MARKET_REGIME_CASES).
3. Les spécialistes mesurent RV/BV et la variance conditionnelle ; ils prévoient l'amplitude, pas le signe.
4. Les traders expérimentés arment sur compression, confirment par une information orthogonale, rangent par percentile, et refusent les expansions d'annonce et matures.
5. Erreurs dominantes : retard assumé non mesuré, grande bougie=régime, seuils copiés, horloge ignorée, coûts constants supposés, repainting (FAILURE_CASES_DATABASE, 15 cas).
6-7. Faux signaux et retards ont la même racine : l'arbitrage σ²/κ²·log(1/α) — on choisit un point sur la courbe, on ne la supprime pas.
8-9. Solutions justifiées : désaisonnalisation walk-forward, BV, percentiles, CUSUM/seuil en compétition honnête, veto coûts conditionnels, tests anti-fuite (matrice VEX_FAILURE_PREVENTION).
10. Pertinent XAUUSD : tout ce qui précède + créneaux (chevauchement, annonces 8h30 ET, creux 17h ET) et exécutable broker.
11. Inadapté chez nous : ATR seul, seuils universels, détecteurs hors ligne en live, order flow sur tick volume CFD.
12. Données : barres bid/ask M1 vérifiées 2021-2026 ; manquent calendrier d'annonces, spécifications FTMO, corpus ticks ré-inventorié (VEX_DATA_AND_DEPENDENCIES).
13. Coûts réels : par état et par créneau, en quantiles, avec veto — la chaîne brut→observable→disponible→exécutable (MICROSTRUCTURE_AND_EXECUTION).
14-16. Organisation : 14 modules (VEX_MODULE_SPECIFICATIONS) ; obligatoires = qualité, désaisonnalisation, classification des sauts, persistance, exécution, journal, incertitude ; optionnel = direction seule.
17. Incertitude : score attaché à chaque état + UNKNOWN à causes journalisées ; l'abstention est une sortie normale et mesurée.
18. Éviter les erreurs connues : matrice de prévention opposable + compteur de tests + préenregistrement.
19. Choix déjà justifiés : D1-D6, D12-D14. 20. À résoudre avant développement : Q1-Q3 de l'étude (reste-à-parcourir net, détecteur de transition, stabilité des paramètres).
## Proposition de conception (argumentée, sans paramètres)
VEX = une chaîne à vetos : données clôturées → qualité → RV/BV
désaisonnalisées par créneau → régime par percentiles →
qualification (persistance, sauts, maturité) → machine à états à
hystérésis portant une incertitude → veto d'exécution par coûts
conditionnels → ÉVÉNEMENT journalisé (jamais un ordre). La
direction, si elle survit à sa propre évaluation, parle après —
jamais avant. Limites assumées : délai incompressible, refus
fréquents possibles, aucune promesse de rentabilité.
**La fin de VEX-003 n'autorise toujours pas à coder VEX.** La
prochaine étape décidable est l'étude d'événements préenregistrée
(design VEX-001) sur les barres vérifiées du dépôt — ou l'arrêt.
Avertissement d'antériorité inchangé : même phénomène net que les
campagnes MA → DUPLICATE et fermeture.
## Limites de cette mission (honnêteté)
Forums non balayés exhaustivement (accès) ; corpus ticks non
ré-inventorié ; aucune mesure nouvelle sur nos données (choix de
la mission) : la maturité documentaire est élevée, la maturité
empirique reste à zéro — c'est exactement ce que l'étude doit changer.
