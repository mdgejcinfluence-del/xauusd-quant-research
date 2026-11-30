# Protocole de validation — design
Chaine obligatoire: (1) separation chronologique stricte;
(2) Purged CV sur les intervalles [label_start, label_end]:
tout evenement d'entrainement dont l'intervalle chevauche un
evenement de test est purge; (3) embargo supplementaire de
15 min (horizon vertical maximal) apres chaque bloc de test;
(4) registre de tous les essais dans TRIAL_LEDGER_CHAIN avant
lecture des resultats (le nombre d'essais N alimente le DSR);
(5) PBO par blocs chronologiques et DSR avec N = nombre total
de configurations essayees dans MA-053 (et, en sensibilite,
296 + N en incluant MA-050/051); (6) White Reality Check en
alternative documentee si PBO inapplicable. Interdits: K-Fold
aleatoire comme preuve, relecture de novembre comme validation.
Statut des periodes: septembre-octobre = developpement consomme;
novembre 2026 = validation historique CONTAMINEE pour toute
nouvelle hypothese (utilisee par MA-048/050/051) — utilisable en
diagnostic, jamais en preuve; decembre 2026 et au-dela (a
collecter, non regardes) = seule validation prospective admissible.