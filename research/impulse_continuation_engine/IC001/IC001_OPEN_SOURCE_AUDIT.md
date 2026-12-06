# IC001_OPEN_SOURCE_AUDIT — audit open source (aucun code exécuté, aucun copié)
Familles auditées via recherche web/GitHub (documentation et README,
pas d'exécution, conformément à la gouvernance) :
- Frameworks de recherche momentum/réversal avec contrôles anti-fuite
  (ex. systematic-strategy-research, momentum-backtest « bias-aware ») :
  bonnes pratiques publiques — signal retardé d'un pas, tests qui
  prouvent la fuite en la réparant, block bootstrap. Leur leçon
  chiffrée est précieuse : sur bruit pur, le pipeline AVEC fuite
  affiche un Sharpe > 5, le corrigé ≈ 0. C'est le risque n°1 d'IC.
- Backtests TSMOM mono-instrument (SPY 12 mois) : sobres, un paramètre
  figé, coûts affichés — confirment que l'honnêteté méthodologique est
  praticable, à un horizon qui n'est pas celui d'IC.
- Détecteurs « impulse/displacement » TradingView/GitHub (niveau C) :
  seuils ATR arbitraires, repainting fréquent, aucune validation
  publiée. NON reproductibles comme preuve ; utilisables seulement
  comme catalogue d'idées de définitions à formaliser proprement.
Risques relevés pour IC-002 : look-ahead par niveaux calculés sur la
journée complète (défaut classique déjà F1 en FA-001), sélection du
meilleur horizon post hoc, coûts omis sur instruments à spread large.
Aucun projet ne fournit de détecteur d'impulsion validé sur XAUUSD :
il n'y a rien à reprendre, seulement des fautes à ne pas refaire.
