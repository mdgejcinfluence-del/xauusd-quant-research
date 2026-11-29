# Famille C — volume et capital
Quatre dimensionnements appliques aux replays chronologiques
(CAPITAL_SCENARIOS_FINANCIAL.csv, FINANCIAL_EVALUATION.json):
fixe 0,01; proportionnel equity x 0,001; proportionnel plafonne
0,05; risque 2% par panier au stop. A 10 000 FCFA, toutes les
variantes et tous les dimensionnements atteignent balance <= 0 en
mars ou avril 2026 sur la trajectoire realisee (le replay s arrete
alors: liquidation simulee). Le dimensionnement change la vitesse
de la ruine, jamais son issue, parce que l esperance par panier est
negative: aucun sizing ne transforme une esperance negative en
esperance positive, il ne fait que choisir l echelle de la perte.
Capital minimal operationnel: NON DEFINISSABLE pour ces moteurs
(la contrainte n est pas le lot minimal mais le signe de
l esperance).