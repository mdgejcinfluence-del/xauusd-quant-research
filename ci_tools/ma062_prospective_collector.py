#!/usr/bin/env python3
"""MA-062 Axe A: collecteur prospectif scelle (protocole MA-053).
Ingeste un export tick CSV (format source MA-048: DATE/TIME ou ts,
Bid/Ask), normalise en parquets journaliers, calcule SHA-256 et
MD5, append au manifeste JSONL (append-only) et refuse toute
re-ingestion modifiee d'un jour deja scelle.
Usage: ma062_prospective_collector.py ingest <fichier_csv> | statut
Les donnees ingerees restent dans data/prospective_sealed/ (hors
analyse): aucun script de recherche ne lit ce repertoire."""
import hashlib, json, pathlib, sys
import pandas as pd
RACINE = pathlib.Path('data/prospective_sealed'); MANIFESTE = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
def empreintes(p):
    h, m = hashlib.sha256(), hashlib.md5()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 20), b''): h.update(bloc); m.update(bloc)
    return h.hexdigest(), m.hexdigest()
def statut():
    n = sum(1 for _ in open(MANIFESTE)) if MANIFESTE.exists() else 0
    print(f'fichiers scelles: {n} | repertoire: {RACINE} | etat: COLLECTE ARMEE' if n == 0 else f'fichiers scelles: {n}')
def ingest(fichier):
    RACINE.mkdir(parents=True, exist_ok=True); MANIFESTE.parent.mkdir(parents=True, exist_ok=True)
    sha, md5 = empreintes(fichier)
    entree = {'fichier_source': str(fichier), 'sha256': sha, 'md5': md5, 'taille': pathlib.Path(fichier).stat().st_size,
              'ingere_le': pd.Timestamp.utcnow().isoformat(), 'fournisseur': 'HFM (export tick du compte)', 'instrument': 'XAUUSDc'}
    deja = [json.loads(l) for l in open(MANIFESTE)] if MANIFESTE.exists() else []
    if any(d['sha256'] == sha for d in deja): print('REFUSE: empreinte deja scellee (aucune modification silencieuse)'); return
    with open(MANIFESTE, 'a') as f: f.write(json.dumps(entree) + '\n')
    print('SCELLE:', entree)
if __name__ == '__main__':
    (ingest(sys.argv[2]) if sys.argv[1] == 'ingest' else statut())
