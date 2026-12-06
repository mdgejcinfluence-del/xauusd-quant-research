# IMPLÉMENTATION MATHÉMATIQUE (fidélité VEX-005 §1-7)
RV (fenêtre 12 rendements M5), BV (produits adjacents, facteur
π/2·W/(W−1)), part de sauts max(0,RV²−BV²)/RV², profil saisonnier
= médiane du même créneau sur 60 jours précédents (jour courant
exclu, min 10 obs), percentile conditionnel sur 20 jours (liste
triée par insertion, rang exact), seuil simple score ≥ 2,0
(réfraction 12 barres), CUSUM calculé pour le journal seulement.
Valeurs par défaut = protocole figé VEX-004, étiquetées non
optimisées ; confirm_bars, min_state_bars, uncertainty_max marqués
TO_CALIBRATE dans config.py. Tests de formules : variance
constante retrouvée, saut injecté (part de sauts élevée),
saisonnalité déterministe neutralisée (0 événement).
