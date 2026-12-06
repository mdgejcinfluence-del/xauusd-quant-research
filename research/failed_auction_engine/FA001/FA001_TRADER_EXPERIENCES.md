# EXPÉRIENCES DE TRADERS (témoignages classés C, enseignements)
Convergences des praticiens AMT/sweep documentés (LuxAlgo,
marketcal, guides ICT/SMC, retours de forums synthétisés) :
- Le niveau doit être ÉVIDENT (veille, session, extrêmes égaux) :
  « si le niveau n'est pas évident, le pool de stops ne l'est pas ».
- La confirmation compte plus que le sweep : clôture réintégrée,
  puis souvent déplacement/structure sur l'unité inférieure ;
  le sweep seul est un CONTEXTE, pas un signal (rejoint le comptage NQ).
- Invalidation propre : re-franchissement de l'extrême du sweep
  (le stop va AU-DELÀ de la mèche, pas dessus) ; cible naturelle :
  l'autre côté du range / POC opposé.
- Erreurs récurrentes : fader chaque mèche (surtout en basse unité
  de temps « des mèches constantes qui ne signifient rien un
  niveau au-dessus »), fader dans une annonce (le spike peut
  continuer), étendre après coup le délai de réintégration autorisé
  (« écrivez le nombre maximal de barres AVANT la session »),
  prendre un niveau mineur intraday contre la tendance supérieure.
- Futures vs OTC : les pools de stops sont plus lisibles sur
  futures (sessions nettes) ; sur CFD XAUUSD, le spread variable
  et les flux broker rendent le « franchissement » lui-même ambigu.
Aucun de ces témoignages n'est une preuve ; ils définissent les
conditions qu'une étude propre devra tester, pas ses conclusions.
