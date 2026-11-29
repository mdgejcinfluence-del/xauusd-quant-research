# Rapport de reproduction REF-C
REPRODUIT EXACTEMENT (par artefacts): resultats mars-septembre 2026
repris des fichiers committes MA-023 et reverifies en MA-022/MA-025
(paniers, PnL, DD concordants a 0,1bp entre artefacts independants).
REPRODUIT PAR TESTS: les cinq regles critiques executees sur series
synthetiques (GOLDEN_TESTS/, 5/5 PASS): entree+cible, plafond+stop,
fenetre horaire, censure des ouverts, absence d entree sans repli.
REPRODUCTION INDEPENDANTE COMPLETE (second moteur): non realisee —
le moteur d origine reste la seule implementation; un second chemin
de calcul fait partie du plan de qualification. NON REPRODUCTIBLE
en l etat: le comportement intra-barre (decisions sur clotures M1
uniquement) et tout rendement de compte (capital/marge absents).
Verdict: REF-C est DOCUMENTEE et REPRODUITE AU NIVEAU DES ARTEFACTS
ET DES REGLES; NON QUALIFIEE POUR LE TRADING REEL.