# SPÉCIFICATIONS CONCEPTUELLES DES 14 MODULES (sans seuils)
Pour chaque module : problème / entrées / opérations / sorties /
erreurs propres / temps réel / statut.
1. Data Input — fournir des barres/ticks bid-ask clôturés en heure
   NY explicite ; erreurs : flux figé, horodatage serveur ; RT oui ; OBLIGATOIRE.
2. Data Quality — détecter trous, doublons, spreads aberrants ;
   sort des drapeaux à veto ; erreurs : faux drapeaux (couverture
   réduite, assumé) ; RT oui ; OBLIGATOIRE.
3. Volatility Measurement — RV (+BV) et un contrôle ; fréquence
   justifiée par signature plot ; erreurs : bruit microstructure ;
   RT oui (barres clôturées) ; OBLIGATOIRE.
4. Seasonal Adjustment — score = mesure / profil du même créneau
   (walk-forward) ; erreurs : profil instable DST/régime ; RT oui ; OBLIGATOIRE.
5. Regime Detection — percentiles conditionnels (COMPRESSION/
   NORMAL) ; erreurs : fenêtre de distribution ; RT oui ; OBLIGATOIRE.
6. Expansion Qualification — persistance + ampleur relative ;
   erreurs : F02/F11 ; RT oui ; OBLIGATOIRE.
7. Jump Classification — part de sauts (RV−BV), discontinuité ;
   erreurs : gaps broker confondus ; RT oui ; OBLIGATOIRE pour qualifier, sinon tout événement saut → non-graduel.
8. Persistence Assessment — durée/efficacité depuis le début,
   projection HAR-like de l'amplitude ; erreurs : sur-confiance ; RT oui ; OBLIGATOIRE (c'est la question « reste-t-il du mouvement »).
9. Expansion State Machine — états et hysteresis (fichier dédié) ;
   OBLIGATOIRE.
10. Directional Analysis — features directionnelles évaluées par
    valeur ajoutée ; RT oui ; OPTIONNEL et supprimable (défaut : absent).
11. Execution Conditions — spread conditionnel par état/créneau,
    fenêtre d'annonce, veto coût ; erreurs : données broker
    absentes → UNKNOWN plutôt que supposition ; RT oui ; OBLIGATOIRE.
12. Signal Output — ÉVÉNEMENT journalisé complet (état, scores,
    contexte, coût estimé, incertitude) ; jamais un ordre ; OBLIGATOIRE.
13. Diagnostics & Logging — journal déterministe incl. refus ;
    métriques (délai estimé, taux de refus, désaccords) ; OBLIGATOIRE.
14. Uncertainty Management — agrège qualité, désaccord RV/contrôle,
    vol-of-vol ; force UNKNOWN/abstention ; OBLIGATOIRE (transversal).
Flux : 1→2→3→4→5→(6,7,8)→9→11→12, 10 en parallèle optionnel de 6-8,
13 partout, 14 surveille 2-11. Aucun flux ne contourne 2 ni 11.
