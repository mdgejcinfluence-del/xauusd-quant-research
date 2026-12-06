# ARCHITECTURE VEX PROPOSÉE (raffinement de VEX-001 A-M)
Neuf couches, chacune avec un droit de veto :
1. Data Input : barres/ticks bid-ask clôturés, heure New York
   explicite. 2. Data Quality : couverture, doublons, prix figés,
   spread aberrant -> drapeaux (un événement sur données douteuses
   est invalidé, pas interprété). 3. Volatility Measurement : RV
   (fréquence justifiée) + BV + un estimateur de contrôle.
4. Seasonal Adjustment : score désaisonnalisé (walk-forward).
5. Regime Detection : percentiles conditionnels + détecteur de
   transition (CUSUM ou seuil simple, à départager dans l'étude).
6. Expansion Qualification : persistance, part de sauts, maturité
   (déplacement déjà réalisé). 7. State Machine (voir fichier
   dédié). 8. Signal Output : ÉVÉNEMENT journalisé (pas un ordre) :
   horodatage, état, scores, contexte, coût conditionnel estimé.
9. Diagnostic & Logging : tout est écrit, refus compris ; le
   journal est le livrable scientifique.
Interfaces : vers l'étude d'événements (L VEX-001) et, seulement
après un verdict positif de l'étude, vers un gestionnaire de
risque indépendant (déjà conçu pour ORB-125). Aucune couche ne
peut contourner la qualité (2) ni le journal (9).
