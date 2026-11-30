# Audit des features de premiere entree (41 entrees testables sur 188)
Couverture: 22 journees Dukascopy partielles; 93 paniers ouvrent un
jour collecte, 41 seulement sont testables en features (barres
disponibles et historique de 61 barres avant l'entree); les autres
restent structurels (heures/flux/paniers seuls). Medians reelles:
achat — z20 -1,57, ret3 +0,56 USD, ret1 -0,33; vente — z20 +1,48,
ret3 -0,72. Fait saillant: 73,2% des premieres entrees reelles ont
un retournement 3m DEJA dans le sens du trade alors que le prix
reste en sur-extension vs EMA20: iroharo semble entrer APRES le
debut du retournement, pas pendant l'impulsion contraire — l'inverse
du trigger MA-043 Mode B (qui exige l'impulsion continue).
Par flux (petits effectifs): T1 z median -1,48 (entrees plus
extensionnees), T3 +0,79 en valeur signee par sens... lecture par
sens dans real_entry_features.csv; T4: 1 seule entree testable,
aucune conclusion. Heures: medianes serveur 7,5 (buy) et 13 (sell),
distribution large dans la session 04-20.