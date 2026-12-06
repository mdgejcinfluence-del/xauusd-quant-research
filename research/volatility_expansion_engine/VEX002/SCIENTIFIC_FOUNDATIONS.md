# FONDEMENTS SCIENTIFIQUES (séparés : publié / observé chez nous / hypothèse)
## Définitions
La volatilité est l'écart-type conditionnel des rendements. La
volatilité HISTORIQUE l'estime sur une fenêtre passée (hypothèse :
le passé récent ressemble au futur proche). La volatilité RÉALISÉE
la mesure à haute fréquence sur une période écoulée (somme des
rendements intraday carrés) : c'est une mesure, pas une prévision.
L'hétéroscédasticité conditionnelle = la variance dépend du passé
(ARCH/GARCH). Les distributions de rendements ont des queues
épaisses : les écarts extrêmes sont beaucoup plus fréquents qu'en
loi normale, ce qui casse les seuils calibrés en gaussien.
## Faits établis (littérature, sources en LITERATURE_REVIEW)
1. Clustering : les grands mouvements suivent les grands, les
   calmes suivent les calmes (autocorrélation des |rendements|).
2. Persistance élevée mais retour à la moyenne : les chocs de
   volatilité s'éteignent en semaines (demi-vie), pas en minutes.
3. La volatilité est prévisible (amplitude), la direction
   beaucoup moins : c'est LA limite structurelle de VEX.
4. Asymétrie : sur actions/indices, la volatilité monte plus après
   les baisses (effet de levier) ; sur l'or, l'asymétrie est moins
   stable et parfois inversée (valeur refuge) — à mesurer, pas à copier.
5. Sauts : une partie des mouvements est discontinue (annonces) ;
   la composante continue est la plus prévisible des deux.
## Observations issues de NOS données (campagnes antérieures)
- Les détecteurs de contraction/expansion testés en stratégies
  complètes (MA-058 à 071) n'ont produit aucun avantage net :
  le phénomène existe, son exploitation par breakout simple non.
- L'effet nocturne et les effets horaires bruts existent en brut
  et meurent aux coûts (OVERNIGHT-124) : la saisonnalité est un
  confondant mesuré chez nous, pas seulement en théorie.
## Hypothèses de conception (à prouver)
Qu'un score d'expansion désaisonnalisé possède un contenu
directionnel conditionnel exploitable après coûts conditionnels.
C'est exactement ce que l'étude d'événements VEX-001 doit trancher.
