# Sequences et memoire — verdict des tests
Famille A (memoire/rearmement par zone extreme): les durees, contacts
et delais depuis premier contact ne distinguent PAS les entrees de
leurs jumeaux (0,37-0,54). NON DISCRIMINANT en l etat teste.
Famille B (compteur d occurrences): le nombre de franchissements est
a 0,50. NON DISCRIMINANT. Famille C (verrou de regime): deja ecartee
par MA-017 (volatilite/spread ~0,5) et non rehabilitee ici.
Famille D (transition d etat): seule la force du retournement a
l instant T0 ressort (0,79); les trajectoires qui y menent sont
indistinguables. Le bot semble donc reagir a l ETAT PRESENT du
retournement plutot qu a son histoire — ou a un etat interne que ni
l histoire des prix ni ses transitions testees ne capturent.
Formulation reglementaire: 'compatible avec un etat interne non
observable, mais non demontre'.