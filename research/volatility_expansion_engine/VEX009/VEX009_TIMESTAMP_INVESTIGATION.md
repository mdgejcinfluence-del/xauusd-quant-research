# INVESTIGATION DE L'ANOMALIE TEMPORELLE (résolue)
Observé : graphique MT5 en septembre 2026 ; événements journalisés
datés d'août-novembre 2020 ; messages horodatés décembre 2026.
Cause établie par lecture du code livré : au PREMIER OnCalculate,
processed_up_to vaut -1, donc l'indicateur traite TOUTES les barres
clôturées de l'historique du graphique (le broker de l'utilisateur
fournit un historique remontant à 2020) et imprime chaque événement
rencontré, sans distinction entre rejeu d'initialisation et temps
réel. Les deux horodatages sont donc corrects chacun dans leur
référentiel : l'horodatage du message MT5 = l'heure système de
l'impression (déc. 2026) ; l'horodatage dans le texte = la barre
analysée (2020). Les événements correspondent bien aux barres
réellement analysées ; aucun événement n'est inventé.
Conséquences documentées : (1) à chaque rechargement (réattachement,
changement de timeframe, recompilation), l'historique est retraité
et les mêmes événements sont réimprimés dans le journal (doublons
de JOURNAL, pas de calcul : les event_id sont déterministes) ;
(2) pendant le balayage initial, rien ne distingue un événement
« nouveau » d'un événement historique.
Correction appliquée (journalisation seulement, aucune règle
scientifique modifiée) : les événements du balayage initial sont
désormais étiquetés « VEX EVENT [REPLAY] », ceux des nouvelles
barres « VEX EVENT [LIVE] », un message marque la fin du rejeu,
et l'entrée InpPrintHistoricalEvents permet de taire le rejeu.
Fichier corrigé : VEX_Measure.mq5 (dossier mql5/ et livraison,
zip régénéré) — recompilation requise côté utilisateur au prochain
usage. Comportement attendu désormais : [REPLAY] en masse au
chargement (ou silence si désactivé), puis [LIVE] uniquement sur
nouvelles barres ; réattachement = nouveau [REPLAY] assumé et visible.
