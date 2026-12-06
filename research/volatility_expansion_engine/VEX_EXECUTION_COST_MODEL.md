# MODÈLE DE COÛTS — conditionnel à l'état, pas une constante
Composantes à modéliser séparément : spread bid-ask (MESURÉ par
état de volatilité : il s'élargit pendant les expansions, c'est
justement là que le moteur veut entrer), commission, swap (positions
tenues au-delà de la session), slippage (fonction de la vitesse du
marché pendant l'expansion), délai d'exécution, conversions.
Exigences : (1) distributions de spread conditionnelles par état
(COMPRESSION/TRANSITION/EXPANSION) calculées depuis les données
bid/ask historiques du projet quand elles existent ; (2) trois
niveaux d'évaluation : idéal (mid), réaliste (spread mesuré +
slippage médian par état), stressé (percentile 90 du slippage) ;
(3) la règle de rejet F10 : si le mouvement net espéré (d'après les
distributions de l'étude d'événements) est inférieur au coût
conditionnel estimé, refus automatique. Un avantage qui disparaît
au niveau réaliste est rejeté, comme toutes les campagnes du projet.
Limite honnête : le spread Dukascopy historique n'est pas le spread
FTMO ; le forward démo reste le seul juge du coût réel (protocole
déjà appliqué pour ORB-125).
