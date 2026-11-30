# Composant G — Protocole prospectif scelle
prospective_manifest_template.json definit le manifeste: identite
du dataset, source, periode, liste des fichiers et leurs hashs,
dates de creation et de scellement, politique d'acces. Regles:
(1) collecte des ticks HFM decembre 2026+ via le pipeline Kaggle
MA-048 (meme normalisation ffill); (2) hashage et scellement
(enregistrement au ledger chaine) AVANT tout acces analytique;
(3) aucune consultation pour optimisation ou choix de seuil;
(4) apres gel d'un modele, une seule evaluation principale;
(5) toute consultation est journalisee. Sans dataset scelle
conforme, aucune mission ulterieure ne pourra presenter de
validation independante — novembre 2026 reste contamine.