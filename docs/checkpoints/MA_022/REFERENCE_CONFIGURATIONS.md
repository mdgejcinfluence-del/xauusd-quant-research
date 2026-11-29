# Registre gele des configurations de reference (NE PAS MODIFIER)
| ID | Scenario | Parametres | Source | Resultat janv-fev 2026 certifie |
| REF-A | V1 reference | repli30<=-15bp + ret3>=0, M1, 04-19h serveur, pas 7,8bp, cible +3,7bp, max 14, sans stop | seq572, script final_backtest_2026_ci.py, commit 0b88353 | 1110 paniers, +8303bp, DD -524bp, 7 ouverts |
| REF-B | sans renforcement | idem, 1 position | idem | 460 paniers, -1579bp, DD -1156bp |
| REF-C | plafonne | max 5 positions + stop panier -60bp | idem | 1318 paniers, +5526bp, DD -156bp |
| REF-D | sans filtre 3min | repli30 seul | idem | 1291 paniers, +8446bp, DD -526bp |
Toute modification cree une NOUVELLE variante avec un nouvel ID.
Resultats en bp par panier cumules: ce ne sont pas des rendements de
compte (capital, marge et levier du compte de simulation non definis).