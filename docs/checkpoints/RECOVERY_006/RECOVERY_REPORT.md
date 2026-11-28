# MISSION 006 — Récupération autonome des 66 partitions (seq527–528)

4 cycles CI exécutés (runs sur `ere_recover66.yml`), rotation par
partition, intégrité exigée : taille exacte du manifeste + magie PAR1 +
lignes relues == manifeste ; tout interstitiel rejeté.

**Résultat : 0/66 récupérées ; 66/66 tentées au moins une fois**
(80 tentatives horodatées dans `AVAILABILITY.json`). Drive renvoie
persistamment des réponses non conformes (interstitiels ~2 Ko) pour ces
fichiers 2020–2026 depuis les IPs CI. L'indisponibilité est donc
établie précisément pour cette fenêtre et cette source ; elle n'est
pas déclarée définitive : le registre conserve chaque tentative, et
tout cycle ultérieur reprend uniquement les manquantes (backoff par
partition, aucun retraitement des 282 partitions Kaggle vérifiées ni
des résultats déjà calculés).

Mission A : analyse poursuivie sur le dossier réel
(`FLUX_A_ANALYSIS_006.json`) — durées d'épisode 14 s / 60 s / 81 s,
fermetures simultanées en panier ; TA-1 compatible non identifiable
(n=3), TA-NULLE reste par défaut ; niveau N2 inchangé.
Mission B : inchangée sur les 282 partitions Kaggle vérifiées ;
GO-LIVE-001 reste PARTIEL (découverte complète, validation ≤2019),
aucun verdict inter-segments. Missions A et B : OPEN.
