# Audit du contrat HFM XAUUSDc
VERIFIE: contract size = 1 (once par lot) — documente au projet et
recalcule depuis le releve certifie: profit USC = ecart de prix x
lots x 100 (ex.: -18,89 x 0,06 x 100 = -113,34 USC, conforme au
releve). Levier fournisseur 1:200 (page HFM). Compte suiveur en USC
(centimes USD). NON VERIFIES (hypotheses etiquetees): lot minimal et
pas de lot 0,01 (increments de 0,01 observes, minimum jamais
documente); stop-out (niveau inconnu); swaps contractuels au-dela
des durees observees (nuls sur 374 trades); marge exacte par compte.
Ces inconnues ne bloquent pas le resultat principal, qui est
insensible a l echelle (voir FINAL_FINANCIAL_REPORT).