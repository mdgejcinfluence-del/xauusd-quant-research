# ANALYSE DES ÉTATS UNKNOWN (38 % sur le corpus, causes mesurées)
Répartition : 35-40 % des barres selon l'année (2021: 40%,
2023: 37%, 2026: 39%) ; pires mois = les mois de
janvier ({'2023-01': 0.605, '2025-01': 0.604, '2022-01': 0.599, '2021-01': 0.595, '2026-01': 0.553}) — débuts de segments après les trous
inter-mois ; meilleurs mois ~26-30 % (segments longs et continus).
Causes, quantifiées sur les journaux (87 943 enregistrements UNKNOWN) :
1. Score indisponible : 16010 cas (~18 %) — profil de
   créneau < 10 observations dans les 60 jours (reprises après trous
   inter-mois et débuts de segments). Le profil de 60 jours est adapté
   à un flux continu (60 obs/créneau) ; il est pénalisant sur CE corpus
   discontinu, ce qui est le comportement protecteur voulu.
2. Qualité/incertitude (~82 %) : fenêtres contenant des barres figées
   (27 969 rendements M5 exactement nuls dans la source) ou des trous
   M5 absents du fichier — u1 (qualité) pousse U au-delà du seuil.
   Sur un flux MT5 continu, les barres M5 existent à chaque minute
   de cotation : cette cause est largely un artefact du dataset de
   recherche, pas du moteur. Elle n'est PAS « corrigée » en relâchant
   les protections (interdit par la mission).
Conclusion : les UNKNOWN ne sont ni un bug ni un taux à optimiser ;
ils mesurent l'écart entre le corpus discontinu et un flux réel.
Périodes suffisamment alimentées : segments continus longs (2023
complet : 63 % de barres hors UNKNOWN malgré les barres figées).
