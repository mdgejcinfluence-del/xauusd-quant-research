# LIMITATIONS DU PORTAGE
L1. Compilation MetaEditor non exécutée (environnement sans MT5) — preuve à produire par l'utilisateur.
L2. Parité MQL5 outillée mais non exécutée : vecteurs, harnais et script fournis ; résultats à produire dans MT5.
L3. event_id : formats différents Python/MQL5 (hash vs timestamp+index), déterministes chacun — unification à faire pendant la parité exécutée.
L4. Bid/Ask historiques MT5 reconstruits (close + spread de barre) : convention d'indicateur, différente des barres bid/ask du corpus Python.
L5. u4 (vol-of-vol) reproduit la bizarrerie du référentiel (plus grands scores triés) : fidélité d'abord ; toute correction doit être décidée des deux côtés simultanément.
L6. Paramètres TO_CALIBRATE toujours non calibrés ; fuseau et coûts broker toujours non mesurés (forward requis).
L7. min_state_bars : le défaut Python vaut 6 (les rapports VEX-007 mentionnaient 2, valeur des tests à configuration réduite) — le portage suit le code, pas le rapport.
