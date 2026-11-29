# Reconciliation financiere MA-038 (cloturee avant toute optimisation)
Registre FINANCIAL_REGISTER_REF_C.csv: exactement 4 045 lignes.
Categories exclusives: clotures avec profit 3854,
clotures avec perte (stops) 185,
ouverts/censures 6, a zero 0. Somme: 4 045.
LES SIX PANIERS MANQUANTS (03_MISSING_SIX_BASKETS_REGISTER.csv):
REF-C-2026-1240 (13 avr.), -1561 (4 mai), -2011 (28 mai), -2439
(19 juin), -3700 (7 sept.), -3830 (15 sept.): tous ouverts=1, fin
absente, 5 positions, censure trou>10min ou fin de serie, P/L latent
-2,04 USD jamais realise. MA-038 les excluait du realise sans les
nommer (3 854+185=4 039 fermes).
ARGENT NON ARRONDY: gagnants +216,08392, perdants -266,63645, total
-50,55253 USD -> affiche -50,55. La somme des composantes affichees
a 2 decimales (-50,56) differe de 0,01: pur artefact d arrondi des
composantes, aucune difference comptable (RECONCILIATION_SUMMARY.json).
SECOND CALCULATEUR (ma039_validator.py, aucun code partage, lecture
ligne a ligne, prix de sortie implicite position par position):
-50,55253 USD, concordance exacte. Identite de contrat verifiee sur
les 374 trades du releve certifie: P&L = sens x (cloture-ouverture)
x lots x 100, ecart maximal 1,4e-11 USC, 374/374.
ESPERANCE VRAIE DE REF-C (fermes, lot 0,01/position): -0,01252 USD
par panier; profit factor 0,810; decouverte et validation negatives
separement (07). Le resultat negatif MA-038 est CONFIRME.