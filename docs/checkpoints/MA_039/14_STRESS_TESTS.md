# Stress tests (definis avant resultats, seq614)
Slippage +1,5bp/position: esperance stress publiee pour chaque
variante et chaque fenetre (FINANCIAL_EVALUATION.json); elle retire
environ 0,013 USD/panier supplementaire et ne change aucun signe
(aucun signe n etait positif). Spread: deja dans les prix Bid/Ask.
Commission/swap: scenario nul documente, sensibilite absorbee par
le stress. Interruptions de donnees: les paniers censures sur trou
>10min restent latents non realises (6 chez REF-C). Periode de
derive prolongee: c est exactement le mecanisme de perte identifie
(profondeur/duree), couvert par les decompositions.