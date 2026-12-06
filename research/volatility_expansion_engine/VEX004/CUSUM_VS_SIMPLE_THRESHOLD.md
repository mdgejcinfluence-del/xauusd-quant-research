# CUSUM CONTRE SEUIL SIMPLE (mêmes données, critère figé)
| | Développement | Évaluation |
|---|---|---|
| Alarmes seuil | 1063 | 1302 |
| Alarmes CUSUM | 2498 | 4008 |
| Fausses alertes* seuil | 227 | 590 |
| Fausses alertes* CUSUM | 1787 | 3296 |
| Délai médian seuil | 0 (par construction) | 0 (par construction) |
| Délai médian CUSUM | 1 barres | 5 barres |
| Événements manqués CUSUM | 158 | 67 |
*au sens du protocole : alarme sans référence (score ≥ 2) sous 12 barres.
Biais déclaré : le délai du seuil est nul par définition de la
référence ; la comparaison porte donc sur le VOLUME d'alarmes,
les fausses alertes et les manqués — pas sur un délai « gagné ».
Interprétation honnête : CUSUM (k=0,25, h=1,0 sur log-score)
accumule les élévations modérées et déclenche en régime simplement
« au-dessus de la moyenne saisonnière », ce qui n'est pas notre
définition d'expansion. Il n'est ni « supérieur » ni « inférieur »
en soi : IL EST MAL CALIBRÉ POUR CETTE DÉFINITION avec ces
paramètres figés. Leçon pour la conception : retenir le seuil
simple désaisonnalisé comme détecteur principal (D8 tranchée),
conserver CUSUM comme piste de recherche à reparamétrer via une
étude dédiée — jamais réglé après lecture sur ces mêmes données.
La complexité doit payer : ici elle n'a pas payé.
