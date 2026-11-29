# Rapport de tests
ci_tools/ma039_tests.py: 15/15 PASS (paniers gagnant/perdant,
renforcements, cout>grain, identite releve, lot min/pas/plafond,
marge, conversion, ouvert non realise, esperance REF-C, categories
4045, slippage, pas de volume fractionnaire). Proprietes de la
section 12 couvertes au niveau du noyau financier et du registre;
les cas broker avances (stop-out exact, swap long) ne sont pas
testables: parametres inconnus, declares tels (18). Un premier
echec de test d egalite flottante (cas 03) a ete corrige en
tolerance 1e-9, sans changer le code financier.