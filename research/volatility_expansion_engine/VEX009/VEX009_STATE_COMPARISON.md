# COMPARAISON DES ÉTATS
Côté Python : la séquence complète des 239 328 états est produite
et stable entre exécutions (déterminisme, 25/25 tests). Les
transitions observées couvrent toutes les transitions autorisées,
aucune interdite (la machine lève/refuse par construction).
Côté MQL5 : la table des transitions est portée à l'identique
(VexStateMachine.mqh) et l'exécution réelle chez l'utilisateur a
traversé au minimum NORMAL→TRANSITION→EXPANSION (événements
émis) ; la séquence barre par barre MQL5 n'est pas disponible
dans l'environnement (voir parité) : la comparaison d'états est
donc structurelle (même table, mêmes gardes) et pas encore
numérique ligne à ligne. Première divergence : inconnue tant que
le vecteur de parité n'a pas été exécuté dans MT5 — procédure fournie.
