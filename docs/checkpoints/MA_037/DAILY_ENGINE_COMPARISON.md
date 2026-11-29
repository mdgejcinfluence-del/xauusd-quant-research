# Comparaison des moteurs (22 journees partielles, memes barres)
| Moteur | Paniers | PnL brut | Net (1,5bp/pos) | Pire flottant | Dangereux | Ouverts (censures) | Stops |
| REF-C | 269 | +1181bp | +405bp | -87bp | 0 | 15 | 7 |
| V04 | 250 | +1226bp | +445bp | -75bp | 0 | 15 | 5 |
| V12 | 283 | +1155bp | +314bp | -75bp | 0 | 15 | 12 |
Les 15 paniers ouverts par moteur sont des censures de trous de
collecte (jours manquants), pas des positions reelles en cours.
Paniers ouverts pendant les fenetres marquees 'episode':
REF-C 75 (+442bp), V04 68 (+402bp),
V12 75 (+475bp) — lecture exploratoire seulement
(definition contaminee par la concatenation, voir
DRIFT_EPISODE_DEFINITION.md).