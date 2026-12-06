# PROTOCOLE DE VALIDATION (pour toute candidate future)
1. Preenregistrement au registre (question, regle, seuil, compteur
   consomme AVANT calcul) — aucun test 'pour voir'.
2. Reproduction des resultats annonces avec les hypotheses de
   l auteur; ecart documente, jamais 'corrige' en silence.
3. Audit des biais: futur (look-ahead), fuite de donnees, repaint,
   survie, selection retrospective de parametres/seuils/heures,
   multiplicite.
4. Couts reels du marche vise (spread, commission, slippage,
   funding/swap, emprunt) mesures ou scenarios prudents declares;
   avantage qui disparait apres couts = rejete.
5. Hors echantillon chronologique strict (train/validation/test,
   walk-forward si pertinent); jamais le segment scelle pour choisir.
6. Robustesse: esperance, PF, Sharpe, Sortino, DD max et duree,
   nombre de trades, exposition, turnover, sensibilite aux couts,
   stabilite par regime, dependance aux trades extremes.
7. Echec au test independant = rejet consigne au registre, pas de
   reoptimisation sur le meme test.
