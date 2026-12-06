# ER001_PRELIMINARY_ARCHITECTURE — architecture conceptuelle PRÉPARATOIRE (aucun code, aucun paramètre figé)
1. Economic Event Registry — livrable de données versionné (type,
   instant officiel, source) ; entrée : calendriers officiels ;
   sortie : registre signé/hashé ; risque : erreur de calendrier.
2. Event Calendar Validation — contrôles de cohérence (DST,
   simultanéités, reports) ; sortie : calendrier validé ou rejeté.
3. Event Classification — type/catégorie/simultanéité ; jamais de
   reclassement après les résultats.
4. Consensus & Surprise Normalization — surprise datée ex ante ou
   substitut déclaré ; sortie : surprise signée/normalisée ou
   « indisponible » (état explicite, pas un zéro déguisé).
5. Pre-Event Market Context — étiquettes VEX en lecture seule,
   spread pré-événement, dérive pré-événement mesurée.
6. Event Timestamp Verification — alignement fuseau (heure
   enregistrée vs ET) prouvé sur les élargissements de spread.
7. Reaction Detection — fenêtre de spike/digestion par type ;
   sortie : réaction classée (présente/absente/ambiguë).
8. Delayed Reaction Monitoring — surveillance post-digestion bornée.
9. Persistence Analysis — persistance vs dissipation mesurées sur
   fenêtres figées (à préenregistrer).
10. Reversal & Dissipation Monitoring — retournement documenté
    comme issue, jamais comme signal automatique.
11. Cross-Market Context — réactions datées des marchés liés (si
    données construites), strictement antérieures aux fenêtres mesurées.
12. Spread & Liquidity Monitoring — spread avant/pendant/après,
    garde d'abstention sur spread dégradé.
13. Event Lifecycle — programmé→publié→digestion→résolu/expiré,
    journal horodaté versionné (patron VEX/FA-002).
14. Classification Output & Logging — événements, refus et
    non-réactions journalisés ; AUCUNE sortie d'ordre.
Chaque composant devra publier ses règles avant usage ; la fuite
classique de la famille (timestamp approximatif) est traitée par
les composants 2 et 6, avant tout le reste.
