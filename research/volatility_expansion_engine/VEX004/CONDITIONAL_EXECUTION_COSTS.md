# COÛTS CONDITIONNELS (mesurés sur bid/ask, rien d'inventé)
- Spread à l'alarme : médiane 1.71 bp (évaluation),
  1.94 bp (développement).
- Par état : calme 4.23 bp vs expansion
  1.81 bp (médianes) — voir l'explication
  (heures liquides + effet prix) dans VEX_EVENT_STUDY_RESULTS.
- Par créneau (heure enregistrée) : ~1,8-2,0 bp la plupart des
  heures ; 21h: 3.56 bp, 22h: 3.09 bp,
  23h: 2.28 bp → veto ou prudence renforcée sur ce créneau.
- Amplitude restante nette de spread : toujours largement
  positive en médiane (amplitude − spread à l'alarme), AVANT
  slippage. Scénarios de slippage ÉTIQUETÉS : à 0,5/1/2 bp par
  entrée-sortie hypothétique, ils ne changent pas le signe du
  constat d'amplitude — mais l'étude n'a pas de direction, donc
  pas de « trade » auquel appliquer un A/R : ces chiffres bornent
  le phénomène, ils ne valident aucune exploitation.
- Inconnu assumé : slippage réel et spreads FTMO (jamais relevés).
