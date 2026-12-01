# Protocole de collecte prospective scellee (Axe A, MA-053 mis en oeuvre)
Collecteur: ci_tools/ma062_prospective_collector.py. Tout nouvel
export tick HFM (decembre 2026 et suivants) doit etre ingere
brut, dans l'ordre chronologique, avant toute analyse: le
collecteur calcule SHA-256/MD5/taille, append l'entree au
manifeste docs/checkpoints/MA_062/sealed_manifest.jsonl
(append-only) et REFUSE toute re-ingestion d'une empreinte
deja scellee ou modifiee. Les fichiers vivent hors analyse
(data/prospective_sealed/); aucun script de recherche ne lit
ce repertoire; l'ouverture d'une periode scellee exigera une
mission distincte pre-enregistree. Schema: meme format que la
source MA-048 (DATE/TIME, Bid, Ask separes), fournisseur HFM,
instrument XAUUSDc, timestamps originaux conserves.
Etat au demarrage de MA-062: recherche sur le Drive connecte
effectuee (requete XAUUSD) — aucun fichier prospectif trouve;
etat declare: COLLECTE ARMEE, zero fichier scelle. Toute
donnee de decembre devra arriver par un nouvel export du
compte, puis etre scellee le jour meme.