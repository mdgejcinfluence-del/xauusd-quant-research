# CONTRATS DES 14 MODULES (objectif, E/S, erreurs, tests, temps réel)
Format par module : Objectif / Entrées → Sorties / Erreurs /
Données insuffisantes / Tests / Temps réel.
1. Data Input — normaliser le flux (barres M1 ou M5 bid/ask) en
   séries horodatées monotones. E: flux broker/fichier → barres
   typées. Erreurs: horodatage décroissant, doublons (dédupliqués
   et comptés). Insuffisant: barre manquante = trou déclaré, jamais
   interpolée. Tests: flux désordonné, doublons. TR: tampon borné.
2. Data Quality — drapeaux par barre (OK, GAP, STALE, BAD_SPREAD,
   MISSING). Un GAP > cfg.max_gap coupe les fenêtres. Insuffisant:
   tout drapeau ≠ OK sur la fenêtre invalide les mesures dépendantes.
   Tests: trous synthétiques, prix figés, spread négatif. TR: O(1)/barre.
3. Volatility Measurement — RV, BV, J (formules spec §1-2) + un
   estimateur de contrôle (Parkinson) pour l'incertitude.
   Erreurs: fenêtre coupée par un GAP → NaN explicite. Tests:
   séries synthétiques à variance connue, saut injecté (J→1).
4. Seasonal Adjustment — S_t (spec §3). Insuffisant: profil
   incomplet → S indisponible → pas de détection (UNKNOWN si durable).
   Tests: série à saisonnalité connue (le score doit la neutraliser),
   anti-fuite (tronquer le futur ne change pas le passé).
5. Regime Detection — Q_t (spec §4) + classe COMPRESSION
   (Q bas durable), NORMAL, ELEVATED. Tests: rang sur distribution connue.
6. Jump Classification — classe J (spec §2). Erreurs: fenêtre de
   produits incomplète → UNKNOWN_JUMP. Tests: saut unique, diffusion pure.
7. Expansion Qualification — combine S, Q, J : QUALIFIED /
   REJECTED (avec cause) / INSUFFICIENT. La cause de rejet fait
   partie de la sortie (journal des refus).
8. Persistence Assessment — âge, amplitude réalisée (percentile),
   efficacité, projection qualitative de décroissance (médiane
   historique des durées, relative). Insuffisant: historique
   d'expansions trop court → persistance INCONNUE (pas inventée).
9. Expansion State Machine — voir VEX_STATE_MACHINE_SPECIFICATION.
10. Directional Analysis (OPTIONNEL, défaut désactivé) — interface
    réservée : reçoit l'événement qualifié, rend un avis séparé
    journalisé ; désactivé ⇒ champ "NOT_EVALUATED". Aucun contrat
    de performance tant que D10 n'est pas tranchée par une étude.
11. Execution Conditions — statut EXEC_OK / EXEC_DEGRADED /
    EXEC_BLOCKED avec causes : spread courant vs distribution
    mesurée par état/créneau (quantiles de configuration), créneau
    configuré dégradé (observation étude 21h-23h, NON promue en
    veto universel : paramètre cfg.degraded_slots, désactivable),
    fraîcheur de l'événement, qualité. Erreurs: spread absent →
    EXEC_BLOCKED (jamais supposé).
12. Uncertainty Management — U_t (spec §7) ; peut forcer UNKNOWN.
13. Signal Output — émet l'événement (schéma JSON, déterministe :
    mêmes entrées+config ⇒ même événement, id déterministe
    hash(instrument, timestamp, version, config_hash)).
14. Diagnostics & Logging — JSON Lines append-only : événements,
    refus avec causes, changements d'état, métriques (compteurs
    d'alarmes, taux UNKNOWN, désaccords). Aucune écriture ne bloque
    le calcul (file bornée, perte comptée).
Contraintes communes : aucune E/S dans les modules 3-10/12 ;
toute erreur produit une valeur explicite (NaN/causes), jamais
une exception silencieuse ; comportement données insuffisantes =
abstention journalisée.
