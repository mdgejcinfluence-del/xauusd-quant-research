# Comparaison economique TRADER_003 / REF-C
| Dimension | TRADER_003 | REF-C | Ecart |
| Selection | ~3-4 paniers/jour, condition fine inconnue | ~19/jour, signal simple | MAJEUR, non identifie |
| Renforcements | pas ~7,8bp, jusqu a 14 positions | 7,8bp, plafond 5 | geometrie proche, bornes differentes |
| Dimensionnement | proportionnel au capital, bascules mesurees | lot unitaire abstrait | MAJEUR, absent de REF-C |
| Sortie | +3,7bp prix moyen, pas de stop observe | +3,7bp, stop -60bp (notre ajout) | protection differente |
| Rotation | attente 146min, capital libre | emplacement quasi continu | opposee |
| Rendement | +51,6% net mesure sur fenetre du releve | bp de prix, % NON CALCULABLE | non comparable |
| Reproductibilite | partielle (selection inconnue) | totale (deux moteurs) | REF-C superieure |
Les deux systemes partagent une mecanique de panier; ils different
par la selection et par toute la couche financiere.