# Phase 4 — Capital, marge, exposition
MESURE (dans les conventions du moteur, lot unitaire abstrait):
exposition maximale = 5 positions simultanees (panier unique), pire
flottant -136bp par rapport au prix moyen sur mars-septembre, duree
moyenne des paniers fermes ~20min. NON DISPONIBLE pour REF-C: lot
reel, taille de contrat, levier, marge initiale/maintenance, devise,
commission, swap, stop-out — le moteur ne les contient pas et les
parametres de TRADER_003 ne sont pas transferables a REF-C.
Scenarios de capital: uniquement exprimables en unites relatives
(perte maximale par panier ~-139bp du prix moyen x exposition
choisie); toute conversion en monnaie exige des hypotheses externes
explicites qui n existent pas encore. Risque de ruine: NON
MESURABLE avec les donnees actuelles (pas de trajectoire de compte);
jamais declare nul. Blocage documente, non contourne.