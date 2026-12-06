# PERFORMANCE (mesurée)
Après optimisation des structures (profil indexé par créneau,
percentiles par liste triée) : relecture complète 239 328 barres
M5 en ~16,5 s, soit ~0,07 ms/barre (budget VEX-005 : < 5 ms/barre —
respecté avec deux ordres de grandeur de marge). La première
version O(n²) dépassait 20 minutes sur le même jeu : défaut
documenté et corrigé, formules inchangées. Mémoire : historique
borné par créneau (profile_days+40 entrées) et fenêtre percentile.
