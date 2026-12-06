# DÉTECTION DE TRANSITION — méthodes comparées (sans futur)
| Méthode | Délai typique | Fausses alertes | Coût calcul | Temps réel | Verdict VEX |
|---|---|---|---|---|---|
| Seuil sur ratio vol courte/vol longue | Rapide mais bruité | Élevées si seuil bas | Faible | Oui | Référence simple à battre |
| CUSUM de Page (variance) | Bon compromis théorique pour un saut d'amplitude donné | Réglables par le seuil h (arbitrage explicite délai/fausses alertes) | Faible | Oui | Candidate principale |
| CUSUM des carrés / scan de vraisemblance hors ligne | Précis en rétrospectif | n/a (regarde le futur) | Moyen | **Non** | Interdit en détection live ; utile pour étiqueter le passé dans l'étude |
| PELT / segmentation binaire | Bon hors ligne | n/a | Moyen | Non | Idem : étiquetage, pas décision |
| Markov-switching (Hamilton) | Lissé, retardé par le filtrage | Modérées | Moyen (refit) | Oui en filtré | Candidate régime (probabilité d'état), à comparer |
| BOCPD (Bayésien en ligne) | Rapide sur ruptures franches | Sensible aux priors | Élevé | Oui | Candidate secondaire ; complexité à justifier |
Fait gênant mais documenté (simulations de la littérature) : un
simple seuil de volatilité roulante est souvent proche de la courbe
délai/fausses-alertes des méthodes sophistiquées dès que les queues
sont épaisses. La méthode retenue devra donc BATTRE la référence
simple hors échantillon, sinon on garde la simple.
