# MESURES DE VOLATILITÉ — comparaison (méthode, forces, limites)
| Mesure | Principe | Forces | Limites | Usage VEX proposé |
|---|---|---|---|---|
| Rendement carré quotidien | 1 observation/jour | Simple | Extrêmement bruitée | Référence basse seulement |
| Volatilité réalisée (RV) | Somme des rendements intraday carrés | Précise, standard | Sensible au bruit si échantillonnage trop fin (bid-ask bounce) ; choix de fréquence critique | Mesure principale (fréquence 5 min à justifier par signature plot) |
| Parkinson (plus haut/bas) | Amplitude de la barre | Efficace (~5x) sous diffusion continue | Sous-estime avec sauts et ouvertures discontinues ; ignore les gaps | Contrôle croisé |
| Garman-Klass | OHLC complet | Encore plus efficace sous hypothèses | Mêmes fragilités (sauts, micro-bruit) | Contrôle croisé |
| Rogers-Satchell | OHLC, dérive autorisée | Robuste à la dérive | Toujours sensible aux sauts d'ouverture | Contrôle croisé |
| Variation bipuissante (BV) | Produits de rendements absolus adjacents | Robuste aux sauts : isole la diffusion continue | Exige assez d'observations ; bruitée en très haute fréquence | Séparer sauts et diffusion (crucial pour les faux départs F4/F9) |
| ATR (Wilder) | Plages vraies lissées | Simple, partout disponible sur MT5 | Mélange sauts et diffusion ; échelle en prix, pas en variance ; lissage arbitraire | Mesure de secours MT5, jamais la référence scientifique |
| Volatilité-de-volatilité | Dispersion de la RV elle-même | Détecte l'instabilité du régime | Deuxième ordre, bruitée | Feature candidate de l'état TRANSITION |
Règle de conception : la mesure de référence se choisit par
critères préenregistrés (erreur de prévision hors échantillon de la
volatilité suivante), jamais par le profit d'un backtest.
