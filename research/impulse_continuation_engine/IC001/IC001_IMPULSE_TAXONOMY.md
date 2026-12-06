# IC001_IMPULSE_TAXONOMY — taxonomie (définitions de travail, aucun seuil)
1. IMPULSION VRAIE (candidate) : déplacement directionnel rapide,
   efficace (peu de retracement pendant le trajet), clôturant près de
   son extrême, suivi d'acceptation (le prix tient le terrain gagné).
2. SIMPLE MOUVEMENT DE VOLATILITÉ : grande amplitude, trajet inefficace
   (allers-retours), clôture au milieu — c'est le territoire VEX
   (amplitude sans direction), pas une impulsion.
3. EXTENSION MATURE : impulsion vraie mais déjà âgée/étendue ; le
   mouvement restant espéré s'effondre, le risque de retournement
   domine. La détecter comme telle est une fonction du moteur, pas un échec.
4. CONTINUATION : après détection, progression nouvelle dans le sens
   de l'impulsion au-delà d'un simple bruit de spread.
5. RETOURNEMENT : perte du niveau d'origine de l'impulsion puis
   progression opposée (le choc était de liquidité ou piégeait).
6. CONSOLIDATION : ni continuation ni retournement — dérive latérale,
   amplitude décroissante ; le temps y détruit toute espérance nette.
7. IMPULSION SANS RESTE : impulsion vraie dont le mouvement était
   déjà consommé à la détection (détection trop tardive par construction).
Relations : un sweep Failed Auction peut DÉMARRER une impulsion
(retournement de piégeage) ou en être le sommet (piège terminal) —
étiquette descriptive FA seulement, aucune autorité (voir FA_CONTEXT).
Le breakout accepté de FA-002 est le cousin germain de l'impulsion
avec acceptation : la frontière IC/territoires rejetés est examinée
sans complaisance dans FAILURE_MODES (F-IC2).
