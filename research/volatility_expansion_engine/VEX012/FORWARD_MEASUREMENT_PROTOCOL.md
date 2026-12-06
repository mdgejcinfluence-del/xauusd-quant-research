# PROTOCOLE DE FORWARD DE MESURE VEX (à préenregistrer avant lancement)
Objectif : mesurer sur flux réel MT5 (compte DÉMO) ce que le corpus
discontinu ne permet pas : taux d'UNKNOWN en conditions continues,
spreads par état et par créneau du broker réel, fuseau confirmé,
comportement [LIVE] de l'indicateur corrigé.
Dispositif : indicateur VEX_Measure corrigé sur XAUUSD M5 (et, si
souhaité, un second instrument), journal Experts conservé, durée
proposée 4 semaines de marché, aucun ordre (l'indicateur ne le peut pas).
Mesures hebdomadaires (figées ici) : part des états sur les barres
nouvelles (hors rejeu), nombre d'événements [LIVE], spread relevé
au moment des événements (à ajouter au journal si le fondateur
l'autorise : champ spread déjà présent dans l'événement MQL5),
incidents (interruptions, UNKNOWN prolongés et leurs causes).
Interdits pendant le forward : modifier un seuil ou un paramètre
en cours de route (toute modification relance le compteur et doit
être préenregistrée), interpréter les événements comme des signaux
de trading, extrapoler une rentabilité.
Critères de lecture à la fin : UNKNOWN en flux continu nettement
inférieur aux 38 % du corpus (attendu qualitatif, pas un seuil de
succès déguisé) ; stabilité des catégories d'événements ; table de
spreads par état/créneau propre au broker — c'est elle qui servira
à toute discussion ultérieure d'exploitabilité.
Le lancement, sa date et l'instrument sont décidés par le fondateur ;
ce protocole ne lance rien.
