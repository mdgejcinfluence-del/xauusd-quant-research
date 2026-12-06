# RAPPORT DE PARITÉ
Réalisé : vecteurs communs JSON (7 scénarios, états barre par
barre, événements attendus), harnais Python qui les régénère et
les auto-vérifie (exécuté : « 7 scénarios auto-vérifiés »), CSV
compagnon pour le script MQL5, script VexParityTest.mq5 qui
applique le moteur aux mêmes barres et écrit les états obtenus.
Procédure de comparaison (à exécuter dans MT5) : 1) copier
vex_vectors_input.csv dans MQL5/Files ; 2) exécuter le script ;
3) comparer vex_vectors_output.csv aux expected_states du JSON
(première divergence = première ligne différente). NON exécuté
ici faute de MT5 : la parité MQL5 effective reste à démontrer —
c'est la limitation principale du verdict. Tests anti-fuite et de
déterminisme : verts côté Python (25/25 relancés) ; leur équivalent
MQL5 découle de la même comparaison barre par barre.
