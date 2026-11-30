# MA-043 — Rapport final
Contexte: transformer la reconstruction MA-040/041/042 en moteur
experimental deterministe. Donnees: releve HFM (374 positions,
totaux reverifies: 374/172/202/+7 323,59 USC, PF 2,76, T et o
extraits), partitions certifiees Dukascopy (proxy declare).
Branche de session Arena; commit voir journal Git; config
configs/iroharo_inventory_dca_v1.yaml (chaque parametre etiquete
observe/deduit/estime).
Reconstruction (Mode A): 188 paniers sans fusion de flux,
374/374 positions, spacings 3,06/3,02 USD et 5,04 min, objectif
de sortie decroissant avec la profondeur (1,64/1,44/0,32 USD).
Moteur: sections 6-8 de la mission implementees (signal estime
EMA20/z-score/impulsion declare comme approximation, grille USD,
prix moyen pondere, sorties sur prix executable, protections
experimentales non originales, journaux de decisions).
Tests: 9/9 PASS (parser, paniers, moteur, no-live).
Mode B: septembre 2026 seulement (recouvrement d une journee
avec le statement), esperance normalisee negative (-1,02 USD par
unite de lot), structure de paniers proche de la reelle,
trailing inutile et desactive.
Comparaison HFM: ecart de cotation median 0,97 USD — les ticks
HFM exacts sont necessaires pour une reproduction fine.
Limites: signal initial inconnu, semantique T inconnue (aucun
flux simule par code T), periode Mode B non recouvrante, swaps et
parametres broker inconnus, MA-042 conserve: ses resultats
negatifs portaient sur l entree REF-C et une grille en bp; ils ne
sont ni effaces ni contredits — la presente mecanique, avec sa
propre entree estimee, aboutit aussi a une esperance negative.
Conclusion: le coeur mecanique (inventaire, grille ~3 USD, prix
moyen, sortie a faible edge, flux separes) est REPRODUIT et
verifie sur les paniers reels; l avantage economique, lui, reste
lie au declenchement initial que nous ne connaissons pas.
Prochaines actions recommandees: ne pas optimiser ce signal sur
septembre (fenetre consommee); si la recherche continue, inscrire
le moteur en prospective sur donnees nouvelles (protocole
MA-035/037) avec parametres figes, ou obtenir des ticks HFM pour
une reproduction fine.