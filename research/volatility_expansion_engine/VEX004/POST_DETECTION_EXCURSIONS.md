# EXCURSIONS APRÈS DÉTECTION (détail)
Table complète dans event_study_results.json (par détecteur,
période, année, horizon 15 min → 4 h) : amplitude restante
médiane, |mouvement de clôture| médian, amplitude nette du spread
à l'alarme, n par horizon. Enseignements :
- L'amplitude croît avec l'horizon mais sous-linéairement :
  l'expansion se dépense progressivement (décroissance médiane
  du score sous 1,0 en 25 à 67 barres M5 selon la période).
- Le rapport |mouvement| / amplitude (~0,35-0,45) quantifie la
  part « aller-retour » : sans couche directionnelle validée,
  l'amplitude n'est pas un gain adressable.
- Secondaire directionnel : NON concluant par construction de
  l'étude (aucune hypothèse directionnelle préenregistrée autre
  que descriptive) ; toute exploitation directionnelle exigerait
  sa propre étude préenregistrée (D10 reste différée).
- Temps de maturité : la médiane de retour au calme a doublé
  entre développement et évaluation (régimes récents plus
  persistants) — un paramètre de durée figé en 2021 serait faux
  en 2026 : argument mesuré pour des durées relatives (percentiles).
