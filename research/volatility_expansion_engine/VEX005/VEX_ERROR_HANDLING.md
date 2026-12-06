# GESTION DES ERREURS
Principes : aucune exception silencieuse ; toute anomalie produit
un drapeau, une cause journalisée et, selon la gravité, UNKNOWN.
| Cas | Comportement |
|---|---|
| Trou > cfg.max_gap | Fenêtres coupées ; redémarrage de fenêtre ; état UNKNOWN jusqu'à warmup |
| Barre dupliquée/désordonnée | Déduplication comptée (Input) ; désordre = rejet de la barre + alarme diagnostic |
| Spread négatif ou nul | Barre BAD_SPREAD ; mesures sur mid suspendues pour la fenêtre |
| Prix figés (barres répétées) | Drapeau STALE ; si durable → UNKNOWN (compression fantôme, F12) |
| Profil/percentile incomplet | Score indisponible → pas de détection ; UNKNOWN si durable |
| Redémarrage du moteur | Rechargement d'historique, warmup, aucun événement rétroactif émis comme « live » |
| Journal plein/indisponible | Perte comptée en mémoire, calcul jamais bloqué ; alarme diagnostic |
| Configuration invalide | Refus de démarrage avec liste des paramètres fautifs (fail-fast) |
| Horloge système incohérente | Timestamps de barres seuls utilisés ; écart journalisé |
Reproductibilité : à données et configuration identiques, la
séquence d'événements est identique (aucune source d'aléa dans v1).
