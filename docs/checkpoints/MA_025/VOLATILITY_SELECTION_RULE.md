# Regle SEL-VOL1 (gelee seq585 — ne plus modifier)
Identifiant: SEL-VOL1. Base: mecanique REF-A inchangee. Regle unique:
refuser l ouverture si la volatilite 60min (ecart-type des rendements
log minute en bp) depasse 5.93bp, seuil = 75e percentile des
vol60 des 3 008 entrees REF-A de mars-septembre 2026 (decouverte),
calcule avant l ouverture des resultats de janvier-fevrier.
Justification economique: eviter de porter un inventaire contrarien
quand l agitation rend la derive plus probable que le retour partiel.
Aucun autre parametre. Toute modification = SEL-VOL2, nouvelle
experience.