# MÉTHODES ET DÉCOUVERTES COMPLÉMENTAIRES (au-delà de VEX-002)
- Détection MULTI-VITESSE : alerte rapide (ratio TR/mesure) +
  confirmation lente (pente/percentile) — gère F01/F02 sans
  prétendre supprimer l'arbitrage délai/fausses alertes.
- BOCPD (Bayésien en ligne) : fournit une probabilité d'état —
  candidat pour la gestion d'incertitude si son coût et ses
  priors sont justifiés ; sinon, désaccord inter-mesures = proxy.
- Cartes de contrôle SPC : équivalent industriel de CUSUM ;
  confirme qu'il n'existe pas de quatrième voie magique.
- Quantiles conditionnels glissants pour les scores : robustes,
  déjà D-proposés ; découverte complémentaire : quantiles PAR
  CRÉNEAU désaisonnalisent et robustifient en une seule étape.
- Signature plot pour choisir la fréquence RV sur NOS données
  (méthode, pas un paramètre copié).
- Vol-of-vol comme entrée de l'état UNKNOWN : quand l'incertitude
  d'estimation dépasse le signal, s'abstenir est la décision.
- Plusieurs « méthodes populaires » sont des variantes d'un même
  principe : squeeze Bollinger/Keltner, BandWidth-percentile et
  ATR-ratio mesurent tous un écart à une distribution récente de
  la dispersion — les combiner n'ajoute pas trois informations.
