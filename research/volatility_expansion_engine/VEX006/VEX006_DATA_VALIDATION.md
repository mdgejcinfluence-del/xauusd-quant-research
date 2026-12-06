# VALIDATION DES DONNÉES
Tests : doublons dédupliqués et comptés, spread négatif → BAD_SPREAD,
trou de 500 min → UNKNOWN forcé, série figée → RV nulle mesurée
(pas d'événement artificiel). Relecture réelle : 34 fichiers M1
audités VEX-004 (1 196 640 lignes) agrégés en 239 328 barres M5 ;
27 969 rendements M5 exactement nuls dans la source (constat :
barres figées fréquentes, d'où la règle STALE à 3 barres et le
traitement explicite de la RV nulle). Mois non contigus : le
profil 60 jours rend le score indisponible en début de mois isolé
(UNKNOWN protecteur) — voir limitations.
