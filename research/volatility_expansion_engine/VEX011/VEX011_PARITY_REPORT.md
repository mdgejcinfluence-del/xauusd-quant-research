# VEX-011 — RAPPORT DE COMPARAISON PARITÉ MT5/PYTHON (fichier réel)
## Fichiers comparés
- MQL5 : vex_vectors_output.csv (utilisateur, MT5 réel) — 1 728 lignes
  de données (sans en-tête), timestamps alignés 1 à 1 avec la référence.
- Python : VEX010_EXPECTED_PYTHON_STATES.csv (référence d'origine,
  NON reconstruite depuis les résultats MQL5).
- Journal 20261206.log (UTF-16, 1 680 lignes) : 1 679 messages de
  l'indicateur VEX_Measure (rejeu de son historique broker, hors
  scénario) et 1 message du script : « VEX parity: termine, sortie
  ecrite: vex_vectors_output.csv » — l'exécution du script est
  confirmée et distinguée des événements de l'indicateur.
## Résultats
- Lignes comparées : 1 728. Correspondances exactes (timestamp +
  état + événement) : **1 718 / 1 728 = 99,42 %**. Divergences : 10 lignes.
- Événements : **8 des deux côtés, aux timestamps strictement
  identiques** (2024.01.04 02:55 → 2024.01.06 00:05).
- Détections (point particulier) : la « détection » du référentiel
  Python = l'entrée en TRANSITION (record DETECTION), distincte de
  la confirmation (entrée en EXPANSION = événement). Comptage dans
  les deux sorties : **12 entrées en TRANSITION des deux côtés,
  8 entrées en EXPANSION des deux côtés** — le script MQL5 les
  comptabilise correctement ; les 4 détections non confirmées sont
  les mêmes épisodes des deux côtés.
- Transitions : 124 (MQL5) contre 123 (Python) — l'écart vient
  d'une entrée EXPANSION_MATURE supplémentaire côté MQL5 (voir cause).
## Les 10 divergences : une seule cause racine
Toutes sont des transitions basées sur l'ÂGE de l'état, effectuées
une barre plus tôt côté MQL5 :
1. TRANSITION→NORMAL (expiration de confirmation) : 4 épisodes
   (02:15, 09:45, 21:00, 07:05) — MQL5 sort après 3 barres de
   TRANSITION, Python après 4.
2. EXPANSION→EXPANSION_MATURE : 3 épisodes décalés d'une barre
   (03:10, 07:05, 00:20), dont un épisode où MQL5 atteint la
   maturité puis DECAY là où Python passe EXPANSION→DECAY.
Cause établie par lecture comparée du code : le référentiel Python
incrémente l'âge au DÉBUT de son étape d'évaluation (puis la
transition le remet à zéro) et lit l'âge AVANT l'étape pour les
conditions confirm_expired et mature ; le portage MQL5 incrémentait
l'âge en FIN de barre. Résultat : chaque condition d'âge se
déclenche une barre plus tôt en MQL5. Aucune divergence de
formule (RV/BV/score) : les 8 événements confirmés, qui exigent
la chaîne complète des calculs, tombent à la même barre.
## Correction appliquée (MQL5 uniquement, référentiel intact)
VexEngine.mqh : l'âge lu par les conditions (age_at_check) est
capturé avant l'étape et l'incrément est fait en début de barre,
à l'image du step Python ; les conditions confirm_expired et
mature utilisent age_at_check. Aucun seuil modifié. Archives
VEX-008 et VEX-010 régénérées avec le moteur corrigé.
## VERDICT : VEX_PARITY_VALIDATED_WITH_LIMITATIONS
Parité démontrée à 99,42 % sur les états et 100 % sur les
événements et les détections, avec une cause racine unique,
comprise et corrigée. La validation complète (1 728/1 728) exige
la ré-exécution courte du script corrigé dans MT5 et la comparaison
du nouveau fichier — même procédure, quelques secondes. Tant que
ce fichier n'est pas produit, le verdict reste WITH_LIMITATIONS :
on ne déclare pas une correspondance qu'on n'a pas mesurée.
