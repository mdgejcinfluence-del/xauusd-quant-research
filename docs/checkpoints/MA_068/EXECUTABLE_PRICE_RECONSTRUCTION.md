# Reconstruction des prix executables (R1 + scenarios R3)
R1: mid externe = (bid+ask Dukascopy)/2; bid/ask synthetiques
= mid -/+ spread_HFM(heure)/2 selon le scenario. R2
(calibration d'un ecart de niveau): REJETEE — l'ecart de
niveau n'est pas mesurable de facon stable apres alignement
(corr 0,58 seulement) et appliquer une translation estimee
sur septembre a janvier-aout serait une hypothese non
verifiable. R3: les trois scenarios de spread (mediane/p75/
p95) encadrent l'incertitude; leurs resultats sont quasi
identiques (voir POLICY_COMPARISON), ce qui montre que le
spread reconstruit n'est pas le facteur limitant — la
dynamique des prix externes l'est. Aucune transformation
n'utilise les resultats du moteur.