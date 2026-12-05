# Robot lancé côté projet — référence 3 mois (2026-06 → 2026-08)
La logique exacte de l'EA (règle figée, aucun paramètre modifié) a
été exécutée ici sur les données USTECH M1 du projet (Dukascopy),
3 derniers mois complets disponibles. Compte simulé 5 000 $,
capital courant, risque 0,5 %. Lots avec hypothèse DÉCLARÉE
1 $/point/lot, pas 0,01 (votre broker réel sera lu par l'EA sur MT5 :
les lots peuvent différer, les signaux non). Prix exécuté simulé =
ouverture de la barre suivante le signal ; spread broker NON inclus
(inconnu tant que l'EA n'a pas tourné chez votre broker).

| Résultat | Valeur |
|---|---|
| Jours traités | 83 |
| Trades | 58 |
| Jours sans signal | 24 |
| Jours sautés (range >1,5 %) | 1 |
| Total R (brut, 1R = largeur du range) | **−11,25 R** |
| R moyen par trade | −0,194 R |
| Solde simulé final | 4 712,41 $ (départ 5 000 $) |

Sans embellissement : sur ces 3 mois, la règle perd. C'est cohérent
avec ce que le projet sait déjà (ORB-125 rejetée comme edge,
p=0,035 ; 2026 était déjà négative dans le backtest). Cette liste
sert de RÉFÉRENCE DE COMPARAISON pour votre Strategy Tester : mêmes
dates, mêmes signaux attendus, écarts à attribuer ensuite (source de
prix Dukascopy vs broker, exécution, spread). Détail trade par trade :
`reference_robot_2026-06_08.csv` (heure du signal ET, entrées
théorique et simulée, stop, distance, lot, R, motif de sortie).
Ce n'est ni un forward, ni une validation : c'est la reproduction de
référence demandée pour éviter des heures de Strategy Tester avant
de décider de lancer le forward démo.

## Prolongation jusqu'au 2026-12-05 (collecte CI 2026-09 a 2026-12)
110 trades du 2026-06-01 au 2026-12-04, total **-12,57 R**,
solde 5 000 -> 4 657,48 $ (-6,85 %). Par mois (R) : juin +4,72 ;
juillet -9,01 ; aout -6,96 ; septembre +0,90 ; octobre -1,07 ;
novembre -1,19 ; decembre (1 trade) +0,04.
**Le plancher du challenge (-6 % = 4 700 $) est franchi le
2026-09-01 (solde 4 688,99 $)** : sans garde-fou, le compte serait
ELIMINE a cette date. Avec le garde-fou interne de l'EA (arret total
a -4 % = 4 800 $), l'EA se serait arrete definitivement avant,
des le premier passage sous 4 800 $. La cible +10 % n'a jamais ete
approchee (maximum +3,54 % le 2026-06-18). Pire jour : -0,5 %
(pause journaliere jamais en danger). Detail complet :
`reference_robot_2026-06_aujourdhui.csv` (110 trades).
Toujours brut, spread broker non inclus : avec couts reels, les
franchissements seraient plus precoces.
