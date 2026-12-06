# RAPPORT FINAL VEX-009 — Étape B
Anomalie temporelle : expliquée (rejeu historique d'initialisation
non étiqueté), corrigée par étiquetage [REPLAY]/[LIVE] dans
l'indicateur (recompilation requise), sans toucher aux règles.
Replay historique Python : référence reproduite à l'identique —
1 049 détections, 1 032 événements, 12 faux départs, 5 interruptions
UNKNOWN, identifiants uniques, préfixe temps réel stable.
Comportement temps réel : anti-fuite, non-duplication et reprise
après interruption vérifiés par les tests et le replay.
Parité : compilation et exécution réelle du MQL5 prouvées chez
l'utilisateur ; comparaison chronologique ligne à ligne outillée
mais non exécutée faute de MT5 dans l'environnement.
**VERDICT : VEX_PARITY_VALIDATED_WITH_LIMITATIONS** — le moteur
MQL5 est le même algorithme (même code de formules, mêmes gardes,
même mécanique d'événements, exécution réelle démontrée), mais la
preuve de parité barre par barre reste à clore par le test court
VexParityTest dans MT5, dont la sortie sera comparée ici à la
première divergence. Aucun trading, aucun ordre, aucun Gemini.
Prochaine étape naturelle : ce test court côté MT5, puis le
forward de mesure sur flux réel (taux d'UNKNOWN, spreads par état)
avant toute discussion d'intégration META ALPHA.
