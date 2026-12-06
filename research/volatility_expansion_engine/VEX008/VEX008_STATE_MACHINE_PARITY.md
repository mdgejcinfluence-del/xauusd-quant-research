# PARITÉ DE LA MACHINE À ÉTATS
Les 7 états, la table des transitions autorisées et le refus des
transitions interdites sont portés (VexTransitionAllowed). Le
défaut historique DECAY→CONTRACTION (épisode jamais clos) est
traité comme en Python corrigé : l'épisode se clôt dès la sortie
du cluster TRANSITION..DECAY (NORMAL/CONTRACTION/UNKNOWN), avec
enregistrement de l'amplitude si EXPANSION a été atteint.
Différence d'interface assumée : Python lève une exception sur
transition interdite (usage bibliothèque + tests) ; MQL5 refuse
la transition et journalise (un indicateur ne doit pas crasher) —
le comportement d'état résultant est identique (pas de transition).
