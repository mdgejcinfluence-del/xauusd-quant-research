# SPÉCIFICATION DE CONFIGURATION (versionnée, hashée par événement)
| Paramètre | Défaut v1 | Origine du défaut | Statut |
|---|---|---|---|
| timeframe | M5 | Étude VEX-004 | Figé v1 |
| rv_window_bars | 12 (60 min) | Protocole VEX-004 figé | Non optimisé |
| profile_days / profile_min_obs | 60 / 10 | Protocole figé | Non optimisé |
| percentile_days / pct_min_obs | 20 / 500 barres | Protocole figé | Non optimisé |
| score_on | 2,0 | Définition d'événement de l'étude | Non optimisé |
| score_hold / score_decay | 1,5 / 1,0 | Hystérésis (decay <1,0 = retour mesuré dans l'étude) | Choix de conception documenté |
| refractory_bars | 12 | Protocole figé | Non optimisé |
| jump_share_max | 0,5 | Protocole figé | Non optimisé |
| confirm_bars / min_state_bars | À calibrer sur vecteurs de test | Conception | PROCÉDURE ci-dessous |
| uncertainty_max, pondérations U | À calibrer | Conception | PROCÉDURE ci-dessous |
| degraded_slots | [21:00-23:00] désactivable | Observation étude (fuseau non confirmé) | NON universel |
| spread_quantile_block | À définir par déploiement (mesure broker) | Conception | Bloquant si absent → EXEC_BLOCKED |
| cusum_k / cusum_h | 0,25 / 1,0 | Protocole (journal comparatif seulement) | Ne déclenche rien |
| clock | À confirmer par déploiement | Limitation L2 | BLOQUANT sessionnel si absent |
Procédure de calibration des paramètres « à calibrer » : sur les
vecteurs de test synthétiques + relecture historique DÉVELOPPEMENT
seule, en choisissant un PLATEAU (zone de valeurs aux résultats
équivalents), jamais un pic ; toute valeur retenue est journalisée
avec sa justification et consomme le compteur de tests si elle
est choisie d'après des données de marché. Aucune calibration sur
l'évaluation 2024-2026 (déjà lue par l'étude, la re-choisir dessus
serait du surajustement).
