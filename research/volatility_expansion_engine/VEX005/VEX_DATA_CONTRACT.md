# CONTRAT DE DONNÉES
## Entrée minimale (par barre, unité cfg.timeframe, défaut M5)
timestamp (horloge cfg.clock, monotone croissant), bid_open/high/
low/close, ask_open/high/low/close OU bid_close/ask_close + mid
OHLC si la source est M1 agrégée par le Service de données.
Champs optionnels : tick_volume (contexte seulement, jamais
utilisé dans les formules v1 — PARTIEL documenté), symbole,
source_id. Toute barre sans bid ET ask valides = barre MISSING.
## Garanties exigées de la source
Monotonie des timestamps ; pas de barre du futur (la barre n'est
livrée qu'à sa clôture + cfg.bar_delay) ; trous explicites
(absence, jamais interpolation par VEX).
## Historique minimal au démarrage
cfg.profile_days + cfg.percentile_days jours valides par créneau
utilisé (à défaut : scores indisponibles, état UNKNOWN assumé).
## Limites héritées (à re-vérifier par environnement)
Les barres de recherche du dépôt : M1 bid/ask, 34 mois non
contigus, fuseau non confirmé — le contrat n'impose pas ces
défauts, il impose de les DÉCLARER dans la configuration de
chaque déploiement (clock, source_id journalisés par événement).
