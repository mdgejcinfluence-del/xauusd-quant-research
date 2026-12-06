# REVUE SCIENTIFIQUE APPROFONDIE (approfondit VEX-001/002)
Volatilité réalisée et haute fréquence : la RV estime la variance
intégrée ; le bruit de microstructure impose un choix de fréquence
(signature plot). Variation bipuissante : estime la composante
continue, robuste aux sauts ; l'écart RV−BV estime la part de
sauts. Détection de sauts individuels (Lee-Mykland) : utile pour
étiqueter, fragile en CFD (gaps de cotation broker).
Volatilité stochastique et mémoire longue : les chocs de
volatilité décroissent lentement (persistance proche d'une racine
unitaire en échantillon) — conséquence conception : les états
doivent avoir une inertie, et les « retours à la normale » sont
lents, donc DECAY est un état à part entière, pas une sortie
instantanée. Volatilité de la volatilité : l'incertitude sur
l'état est elle-même variable → justifie une sortie d'incertitude
explicite (UNKNOWN/probabilité d'état) plutôt qu'une étiquette dure.
Détection séquentielle : théorie de Page/CUSUM (optimalité sous
hypothèses pour un saut d'amplitude donnée) ; résultats récents
(arXiv 2006.03283 ; synthèses risque 2026) : le délai croît comme
σ²/κ² · log(1/α) — un petit saut (κ faible) est structurellement
lent à détecter à fausses alertes contrôlées ; les règles simples
(volatilité roulante vs seuil) se situent près de la même courbe
d'arbitrage en simulation. Page-Hinkley : dérives progressives.
Bayésien en ligne (BOCPD) : probabilités d'état élégantes, coût et
priors à justifier ; HMM/Markov-switching : états interprétables,
estimation hors ligne délicate en quasi-temps réel. PELT/
segmentation : rétrospectif uniquement (étiquetage d'étude).
Contrôle statistique des procédés (SPC) : cartes de contrôle =
même arbitrage, vocabulaire industriel, rien de magique.
Mesures robustes/quantiles : quantiles conditionnels et MAD pour
les scores ; HAR (Corsi) pour prévoir l'amplitude à plusieurs
horizons — prévoir la volatilité reste possible, le signe non.
