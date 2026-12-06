# CATALOGUE DES MÉTHODES (15 méthodes, détail dans METHOD_COMPARISON.csv)
Principes en une ligne : (1) Écart-type roulant : dispersion des
rendements sur fenêtre fixe. (2) ATR : moyenne des plages vraies
(écarts incluant les gaps), en unités de prix. (3) Volatilité
réalisée : racine de la somme des rendements intraday carrés.
(4) Parkinson : variance depuis plus haut/plus bas (efficace sous
diffusion). (5) Garman-Klass : OHLC complet, plus efficace sous
hypothèses idéales. (6) Rogers-Satchell : OHLC tolérant la dérive.
(7) Yang-Zhang : combine gap de nuit + intraday, le plus complet
des estimateurs OHLC quotidiens. (8) EWMA (RiskMetrics λ=0,94) :
moyenne exponentielle, pas d'ancre long terme. (9) GARCH et
variantes (EGARCH/GJR pour l'asymétrie) : variance conditionnelle
paramétrique, prévisions multi-horizons. (10) CUSUM de Page :
accumulation de preuves pour un saut d'amplitude donné.
(11) Page-Hinkley : variante CUSUM pour dérives de moyenne/variance.
(12) Ruptures statistiques hors ligne (PELT, segmentation) :
étiquetage rétrospectif, jamais de décision live. (13) Percentiles
conditionnels : position de la volatilité courante dans sa propre
distribution récente (robuste, sans loi supposée). (14) Normalisation
saisonnière : division par le profil d'heure type (voir
INTRADAY_SEASONALITY). (15) Méthodes robustes (MAD, quantiles,
bipower) : limiter le poids des extrêmes et isoler les sauts.
Aucune méthode n'est déclarée gagnante ici : le choix se fera sur
critères préenregistrés dans l'étude (erreur de prévision de la
volatilité suivante, délai/fausses alertes), jamais sur un profit.
