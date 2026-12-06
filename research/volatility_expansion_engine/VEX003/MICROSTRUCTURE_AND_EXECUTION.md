# MICROSTRUCTURE ET EXÉCUTION (chaîne de valeur d'une expansion)
Quatre mouvements à ne jamais confondre : (1) BRUT : déplacement
total de l'événement ; (2) OBSERVABLE après détection : brut moins
la part consommée pendant le délai de détection (borné par la
théorie, F01) ; (3) DISPONIBLE après coûts : moins spread
conditionnel, slippage, commission, conversion ; (4) EXÉCUTABLE :
ce qui reste compte tenu de la latence et des règles du broker.
Nos campagnes montrent que (1)→(4) s'effondre typiquement entre
2 et 5 bp de coûts effectifs ; en expansion, le spread s'élargit
au moment même de l'entrée envisagée (F07) et, sur l'or CFD, le
coût relatif double aux heures creuses (XAUUSD_DEEP_ANALYSIS).
Caractérisation des coûts par régime (méthode, à appliquer dans
l'étude) : distribution du spread minute (données bid/ask du
dépôt) conditionnée par état VEX et par créneau ; quantiles, pas
moyennes ; slippage non observable sans exécution → scénarios
prudents étiquetés (règle du projet), jamais inventés.
Tick volume : compte des cotations ; correspondance PARTIELLE
avec l'activité (ETUDE-VOLUME-001) → contexte seulement.
Conséquence conception : la couche Execution Conditions n'est
pas un « filtre de plus » : c'est un veto mesuré, et son taux de
refus fait partie des résultats à publier (un moteur qui refuse
99 % doit le démontrer utile, pas le cacher).
