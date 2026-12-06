# ER002_DATA_FEASIBILITY_MATRIX — verdict de faisabilité (Phase 2)
| Exigence | État | Preuve |
|---|---|---|
| Calendrier officiel gratuit (BLS/Fed) | FAISABLE | Fed : 43 dates FOMC extraites ; BLS : archives annuelles officielles, structure vérifiée |
| Horloge du corpus | ÉTABLIE : UTC | 3 contrôles indépendants (pause quotidienne DST-US, ouverture dominicale, chocs FOMC 18/19 UTC) |
| Consensus historique ex ante gratuit | ABSENT (catégorie A vide) | aucune source vérifiée ; achat et reconstruction interdits |
| Substitut déclaré | DISPONIBLE avec limites | réaction de digestion (prix) ; écart à la valeur précédente (vintages officiels) |
| Nombre d'événements | FAIBLE : ~68 (08:30 ET) / 21 FOMC dans 34 mois non contigus | comptages EVENT_SAMPLE_SIZE |
| Puissance | INSUFFISANTE par catégorie ; LIMITE en regroupé unique | MDE 8-17 bp selon périmètre |
| Spreads mesurables autour des annonces | OUI en M1 (hors minutes figées) | médiane 1,95 bp ; règles d'exclusion requises |
| Coûts complets (slippage/commission) | NON observables | scénarios étiquetés uniquement |
VERDICT PHASE 2 : `DATA_FEASIBILITY_LIMITED`. Ni acceptable en périmètre complet (le consensus manque et la puissance par catégorie est insuffisante), ni insuffisant au point de fermer : une question unique, regroupée, structurelle, avec forward vivant comme vrai hors-échantillon, reste testable honnêtement. La Phase 3 est donc conduite en PÉRIMÈTRE RÉDUIT.
