#!/usr/bin/env python3
"""MA-053 Composant E: registre d'essais renforce (JSONL append-only,
hashes de config/donnees). Repond: combien de variantes, quels
parametres, quelles periodes contaminees. Relie au ledger chaine."""
import hashlib, json, pathlib
import pandas as pd

REGISTRE = pathlib.Path('docs/checkpoints/MA_053/experiment_registry.jsonl')

def hash_fichier(chemin) -> str:
    h = hashlib.sha256()
    with open(chemin, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 20), b''): h.update(bloc)
    return h.hexdigest()

def hash_config(config: dict) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()

def enregistrer(essai: dict, chemin=REGISTRE):
    chemin = pathlib.Path(chemin); chemin.parent.mkdir(parents=True, exist_ok=True)
    existants = [json.loads(l) for l in chemin.read_text().splitlines()] if chemin.exists() else []
    essai = dict(essai); essai['trial_id'] = f"TRIAL-{len(existants) + 1:05d}"
    for cle in ('config_hash',):
        if cle not in essai and 'config' in essai: essai[cle] = hash_config(essai['config'])
    with open(chemin, 'a') as f: f.write(json.dumps(essai, default=str) + '\n')
    return essai['trial_id']

def compter(chemin=REGISTRE):
    if not pathlib.Path(chemin).exists(): return {'essais': 0}
    lignes = [json.loads(l) for l in pathlib.Path(chemin).read_text().splitlines()]
    return {'essais': len(lignes), 'statuts': __import__('collections').Counter(l.get('result_status') for l in lignes) if lignes else {}}
