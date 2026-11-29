# RAPPORT DE DECISION MA-020 — Forensic Entry Engineering
1. Condition observable declenchante: AUCUNE condition complete. La
composante la plus solide reste la force du retournement 3min a
l instant de la cloture M1, apres repli contraire.
2. Familles d entrees: heterogeneite descriptive (repli fort/modere,
amplitudes differentes entre fenetres); separation robuste non
demontrable a n=28.
3. Faux jumeaux: appariement a moins d un ecart standardise pour
15/28 entrees; a T0 et sur les trajectoires, ils sont pratiquement
indiscernables des entrees.
4. Instantane contre sequence: les trajectoires T-30..T0 ne
distinguent pas les entrees de leurs jumeaux (0,37-0,54); seul
l instant T0 ressort (0,79). Le bot reagit davantage a l etat present
qu a l histoire observable — ou a un etat interne invisible.
5. Memoire/rearmement: NON DISCRIMINANT aux tests (durees, contacts).
6. Compteur/sequence: NON DISCRIMINANT (franchissements a 0,50).
7. Verrou de regime/microstructure: REJETE comme discriminant
(volatilite, spread; flux broker rejete en MA-019).
8. Etats precedents du bot: aucune amelioration mesuree.
9. Entrees indiscernables: au moins 15/28 ont un faux jumeau quasi
identique sans entree.
10. Part reconstruite: architecture, gestion et signatures
d activation; la condition fine reste la seule inconnue.
11. Informations manquantes: parametres/journal de l EA, ticks natifs
du broker, ou beaucoup plus d episodes alignes.
12. Prochaine etape rationnelle: STOP sur ce corpus — toute nouvelle
analyse des memes 28 entrees serait du surapprentissage. La recherche
ne peut reprendre que sur une information nouvelle (export du
terminal du bot, historique natif, ou nouvelle fenetre massive
alignee). Resultat de mission: C — LIMITE D IDENTIFICATION
DEMONTREE et quantifiee, avec elimination documentee des familles
testees. Moteur I: limite confirmee; edge economique toujours NON
VALIDE; backtest 2026 inchange (NON CONCLUANT, seq572-574).