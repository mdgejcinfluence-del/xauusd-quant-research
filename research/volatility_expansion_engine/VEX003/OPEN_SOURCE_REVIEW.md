# REVUE OPEN SOURCE (GitHub exploré ce jour, lecture seule)
Recherches `gh api search` : "volatility regime detection",
"realized volatility bipower". Constat : l'écosystème public est
pauvre en détection d'expansion rigoureuse — dépôts de régime
généralistes à faible adoption (ex. taylorjmellon/market-regime-detection,
5 étoiles ; hfvol pour la volatilité haute fréquence, 1 étoile),
aux côtés des bibliothèques sérieuses déjà inventoriées en
VEX-001 (Rbeast, TCPD, TSCP2, régimes GARCH). Aucun dépôt examiné
ne fournit : désaisonnalisation walk-forward, coûts conditionnels,
ou tests temporels stricts. Erreurs d'ingénierie récurrentes
observées dans ce type de code (et documentées par les guides
TradingView) : calcul sur bougie en formation, accès unité
supérieure sans décalage, paramètres par défaut copiés sans
justification, absence de journal des refus.
Éléments réutilisables CONCEPTUELLEMENT : primitives de rupture
hors ligne pour l'étiquetage d'étude ; estimateurs HF (RV/BV).
Incompatibles avec VEX : tout signal « prêt à trader » sans
couche coûts, tout code dont la provenance/licence n'est pas
vérifiée. Règle héritée du projet : aucun code externe exécuté
sans inspection ; cette mission n'en a exécuté aucun.
Contrainte MT5/MQL5 à retenir : pas de bibliothèque statistique
riche ; les recalibrages (GARCH) en continu y sont impraticables
proprement — d'où des statistiques récursives simples (EWMA,
CUSUM, percentiles sur tampons) si un jour un code est autorisé.
