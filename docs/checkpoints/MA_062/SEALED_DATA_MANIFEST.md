# Manifeste des donnees scellees
Fichiers scelles a ce jour: 0. Manifeste technique (cree a la
premiere ingestion): sealed_manifest.jsonl (JSONL append-only,
une ligne par fichier: source, SHA-256, MD5, taille, date
d'ingestion UTC, fournisseur, instrument). Versions de schema:
v1 = format source MA-048. Interruptions et manques devront
etre documentes fichier par fichier lors des ingestions
(jours absents, trous > 10 min selon la regle historique du
programme). Rien n'a ete collecte, modifie ni supprime dans
cette mission: la collecte est armee et en attente du premier
export posterieur au 2026-11-30.