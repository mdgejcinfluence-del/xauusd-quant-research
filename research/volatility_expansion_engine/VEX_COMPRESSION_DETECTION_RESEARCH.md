# COMPRESSION — méthodes candidates et questions ouvertes
Candidates à comparer (jamais par profit) : percentile d'ATR,
percentile de RV roulante, contraction de range, écart-type des
rendements, largeur de Bollinger (BBW), ratio vol courte/vol longue,
estimateurs de range (Parkinson), résidu de prévision de volatilité,
mesures multi-échelles.
Questions que seule l'étude peut trancher : la profondeur prédit-elle
(plus c'est comprimé, plus l'expansion suivante est forte) ? La
durée prédit-elle ? Une contraction graduelle diffère-t-elle d'une
chute brutale de volatilité ? La compression relative à la même
heure bat-elle la compression absolue ? Comment distinguer
compression « vraie » et faible liquidité (voir F8 : couverture de
ticks et spread doivent accompagner le diagnostic) ?
Antériorité projet à ne pas ignorer : les détecteurs de contraction
classiques ont déjà été testés chez META ALPHA dans des stratégies
complètes et rejetés ; l'étude d'événements devra donc mesurer le
PHÉNOMÈNE (que se passe-t-il après une compression, en moyenne,
après coûts), pas resservir une stratégie de breakout déguisée.
