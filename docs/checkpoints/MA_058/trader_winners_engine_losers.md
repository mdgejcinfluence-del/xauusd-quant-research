# Gagnants du trader que le moteur perd (etape 7.1)
Un seul panier pour M1 (TRADER_WIN_ENGINE_LOSS: 1): T1-B-001
(buy, 2026-09-30), trader +0,34/unite apres 10 positions et
~15 h de portage; le moteur, plafonne par son hard stop a
35 USD adverses sur prix moyen, realise -35,13/unite. M0 en
perd 8. Reponse aux questions posees: notre moteur ne sort pas
trop tot sur les gagnants ordinaires (il en bat ou egale 180);
il perd exactement la ou le trader tolere un drawdown que nos
regles declarent inacceptable. C'est un choix de risque, pas
une erreur de calibration: sans le hard stop, ce panier aurait
pu aussi bien continuer contre le trader.