#!/usr/bin/env python3
"""MA-053 Composant A (adaptateurs): convertit des sorties de
generateurs existants (MA-048/050/051: time, side) au schema
standard MA-053, en remplissant entry_bid/ask depuis la grille 1s.
Aucune nouvelle famille n'est inventee."""
import json, pathlib, subprocess
import pandas as pd
import sys
sys.path.insert(0, 'ci_tools')
from ma053_event_schema import fabriquer_event_id, hash_params, valider_evenement

def commit_courant():
    try: return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], text=True).strip()
    except Exception: return 'inconnu'

def convertir(signaux: pd.DataFrame, grille: pd.DataFrame, family: str, family_version: str,
              generator_name: str, params: dict, source_dataset: str):
    lignes = []
    for _, s in signaux.iterrows():
        t = pd.Timestamp(s.time).floor('s')
        if t not in grille.index: continue
        g = grille.loc[t]
        ev = {'event_id': fabriquer_event_id(family, t, s.side), 'family': family, 'family_version': family_version,
              'side_candidate': s.side, 'symbol': 'XAUUSDc', 'ts_event': str(t),
              'entry_bid': float(g.bid), 'entry_ask': float(g.ask), 'entry_mid': float((g.bid + g.ask) / 2),
              'spread': float(g.ask - g.bid), 'source_dataset': source_dataset,
              'source_partition': str(t.date()), 'primary_params_json': json.dumps(params, sort_keys=True),
              'primary_params_hash': hash_params(params), 'generator_name': generator_name,
              'generator_version': family_version, 'git_commit': commit_courant(),
              'created_at': str(pd.Timestamp.now('UTC'))}
        valider_evenement(ev); lignes.append(ev)
    return pd.DataFrame(lignes)
