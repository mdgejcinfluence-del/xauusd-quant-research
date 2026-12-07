# IC002_R1_FIVE_LEVEL_VALIDATION_PLAN — critères futurs (Phase 6)
NIVEAU 1 (technique) : tests unitaires des formules (score, ER, profondeurs), gestion des barres figées et des journées absentes (états explicites, jamais de calcul trans-trou), anti-fuite par troncation, déterminisme et rejeu à hash identique, transitions d'états journalisées.
NIVEAU 2 (comportemental, 1 mois) : mois choisi par règle aveugle (premier mois complet au sens META-001 disponible après le gel du code — jamais choisi sur ses résultats) ; mesurer détections, motifs de rejet F1-F8, délais de correction/reprise, invalidations ; aucune métrique de rentabilité présentée comme preuve.
NIVEAU 3 (historique élargi) : uniquement les journées classées utilisables, résultats rapportés PAR BLOC de journées présentes, jamais comme « 34 mois continus » ; stabilité par régime de volatilité et par période.
NIVEAU 4 (hors échantillon) : périodes exclues de toute conception/calibrage, déclarées avant le niveau 3 ; aucun réemploi après lecture.
NIVEAU 5 (forward) : observation temps réel sans ordre, comparaison aux spreads/coûts broker réels, journal horodaté ; durée minimale à fixer par le fondateur en nombre d'événements qualifiés, pas en jours de calendrier.
Chaque niveau est un portail : échec documenté = arrêt, pas un réglage.
