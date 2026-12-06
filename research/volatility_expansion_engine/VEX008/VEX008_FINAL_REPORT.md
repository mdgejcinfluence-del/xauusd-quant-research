# RAPPORT FINAL VEX-008 — portage MQL5
Construit : 6 fichiers MQL5 (configuration, mesures, machine à
états, moteur complet, indicateur d'observation sans aucune
capacité d'ordre, script de parité par fichiers), vecteurs de
parité communs (7 scénarios auto-vérifiés côté Python), harnais
de régénération/comparaison, 15 livrables. Le référentiel Python
n'a pas été modifié (25/25 tests toujours verts).
Fidélité : formules portées sans approximation, transitions et
vetos reproduits (y compris la clôture d'épisode corrigée en
VEX-007), paramètres et statuts TO_CALIBRATE préservés, protections
UNKNOWN intactes, percentile d'amplitude porté.
**VERDICT : MQL5_PORT_IMPLEMENTED_WITH_LIMITATIONS** — le portage
est construit et la parité est outillée, mais deux preuves restent
à produire DANS MetaTrader 5 : la compilation MetaEditor (0 erreur
exigée) et l'exécution des vecteurs de parité (états identiques,
première divergence localisée le cas échéant). Déclarer A sans
ces preuves serait exactement le genre d'affirmation que ce
projet refuse depuis le début. Prochaine étape : compilation et
parité exécutée côté utilisateur, corrections éventuelles ici,
puis forward de mesure sur flux réel. Aucun trading n'est
introduit : l'indicateur observe et journalise, point.
