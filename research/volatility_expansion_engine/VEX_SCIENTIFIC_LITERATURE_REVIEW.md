# REVUE SCIENTIFIQUE — ce qui est établi, ce qui ne l'est pas
| Sujet | Établi (littérature) | Non établi / à prouver chez nous |
|---|---|---|
| Regroupement de volatilité (clustering) | Les rendements absolus/carrés sont positivement autocorrélés ; ARCH (Engle 1982) / GARCH (Bollerslev 1986) le capturent ; persistance α+β souvent 0,98-0,995 en quotidien (demi-vie des chocs de semaines) | Que la DURÉE ou la PROFONDEUR d'une compression prédise l'expansion suivante : pas de résultat canonique |
| Persistance ≠ direction | Les modèles de volatilité prévoient l'AMPLITUDE, pas le signe ; c'est un résultat central et robuste | Toute prétention inverse doit être démontrée, pas supposée |
| Volatilité réalisée (RV) | Somme des rendements intraday carrés ; prévision de volatilité meilleure que le seul rendement quotidien (Andersen-Bollerslev ; HAR de Corsi pour les horizons courts) | La fréquence d'échantillonnage optimale par instrument chez un broker CFD (bruit de microstructure) |
| Saisonnalité intraday | Forme en U sur les actions (forte à l'ouverture/clôture, creux en mi-journée), rotation des places sur le FX ; corrélation des profils d'une année à l'autre ~0,91-0,96 ; la retirer AVANT tout modèle (sinon les autocorrélations mesurent l'horloge, pas le marché) | La stabilité du profil par régime et autour des changements d'heure (DST US/Europe décalés de 2-3 semaines) |
| Sauts vs diffusion | Variation bipuissante (Barndorff-Nielsen & Shephard 2004) : RV − BV estime la part de sauts ; la composante continue est la plus prévisible, les sauts peu | Fréquence/taille des sauts sur les CFD FTMO (écarts broker inclus) |
| Changement de régime | Markov-switching (Hamilton) et détection de rupture : compromis fondamental délai/fausses alertes ; un détecteur simple (vol roulante) est souvent proche des méthodes sophistiquées sur données simulées | Le meilleur compromis SUR NOS DONNÉES, mesuré hors échantillon |
| Compression → expansion (« squeeze ») | Littérature de praticiens abondante (Bollinger Band Width, TTM Squeeze), preuves académiques faibles et rarement nettes de coûts | Tout : c'est précisément l'objet de l'étude d'événements proposée |
| Étude V-EXPLODE (SSRN 2025, citée par la mission) | Cadre compression/expansion publié | Résultats NON acceptés comme preuve : pas de reproduction indépendante, coûts et sélection à auditer avant tout usage |
Sources consultées le 2026-12-06 : Andersen & Bollerslev (1997),
Barndorff-Nielsen & Shephard (NBER WP 11775), revues de synthèse
GARCH et détection de rupture (voir VEX_GITHUB_REPOSITORY_INVENTORY).
