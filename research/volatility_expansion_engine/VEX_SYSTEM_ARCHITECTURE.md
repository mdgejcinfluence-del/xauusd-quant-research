# ARCHITECTURE VEX (proposition, composants A-M)
| Couche | Entrées | Sorties | Méthodes | Conditions d'échec |
|---|---|---|---|---|
| A. Ingestion | ticks/barres bid-ask MT5 | flux horodaté propre | lecture fermée sur barres clôturées | trou > seuil -> état données invalide |
| B. Qualité | flux A | flux validé + drapeaux | doublons, intervalles vides, prix figés | couverture insuffisante -> NO TRADE (F8) |
| C. Désaisonnalisation | série B + profil appris (walk-forward) | rendements désaisonnalisés | modèle multiplicatif, profil médian par intervalle | profil instable -> retour profil par session |
| D. Mesure de volatilité | rendements C | RV, BV, estimateurs de contrôle | RV 5 min, BV, Parkinson/GK en contrôle | désaccord extrême RV/estimateurs -> prudence |
| E. Compression | RV désaisonnalisée | score de compression + durée | percentile roulant préenregistré | faible liquidité confondue (B doit confirmer) |
| F. Transition | scores D/E | alarme horodatée | CUSUM de Page ou seuil simple (à battre en étude) | fausses alertes au-delà du budget fixé |
| G. Classification d'expansion | D/F + part de sauts | GRADUELLE / SAUT / MIXTE | RV-BV, persistance k intervalles | saut pur -> pas de signal automatique (F4/F9) |
| H. Direction | prix + niveaux | score directionnel ou abstention | features comparées une à une (valeur ajoutée mesurée) | efficacité insuffisante -> NO TRADE (F6) |
| I. Rejets faux départs | C-J | veto motivé F1-F10 | règles de TAXONOMIE, chacune testée | rejet non prouvé -> retiré |
| J. Coûts | spread conditionnel, état | coût estimé + porte F10 | distributions par état (modèle de coûts) | coût >= mouvement espéré -> refus |
| K. Journal d'événements | toutes couches | log déterministe horodaté | écriture systématique, refus inclus | absence de log = bug bloquant |
| L. Interface validation | événements K | datasets d'étude | exports horodatés sans futur | n/a |
| M. Interface risque (futur, indépendant) | signal validé | taille/ordre ou refus | gestionnaire séparé (déjà conçu pour ORB-125) | limites FTMO dépassées -> refus |
États : NORMAL -> COMPRESSION -> TRANSITION -> EXPANSION ->
QUALIFICATION_DIRECTIONNELLE -> (MATURÉ/ÉPUISE | INVALIDÉ) ->
NO_TRADE par défaut à chaque étape. Aucun état ne force un trade :
NO TRADE est la sortie normale d'un système qui refuse le bruit.
Calcul MT5 : tout est faisable en barres clôturées M1/M5 avec des
statistiques roulantes O(1) par barre ; CUSUM et percentiles sont
peu coûteux ; BOCPD et refits Markov fréquents sont les seuls
composants à risque de charge — à n'ajouter que s'ils battent les
références simples dans l'étude.
