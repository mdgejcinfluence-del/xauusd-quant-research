#!/usr/bin/env python3
"""MA-053 Composant A: schema standard d'evenement candidat.
Un evenement n'est pas une transaction: c'est une occasion detectee
par un generateur primaire. Validation stricte du schema."""
import hashlib, json

CHAMPS_OBLIGATOIRES = ['event_id', 'family', 'family_version', 'side_candidate', 'symbol',
                       'ts_event', 'entry_bid', 'entry_ask', 'entry_mid', 'spread',
                       'source_dataset', 'source_partition', 'primary_params_json',
                       'primary_params_hash', 'generator_name', 'generator_version',
                       'git_commit', 'created_at']

def hash_params(params: dict) -> str:
    return hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]

def fabriquer_event_id(family: str, ts_event, side: str) -> str:
    ms = int(pd_timestamp_ms(ts_event))
    return f'EVT-{family}-{ms}-{side.upper()}'

def pd_timestamp_ms(ts) -> float:
    import pandas as pd
    return pd.Timestamp(ts).timestamp() * 1000

def valider_evenement(ev: dict) -> None:
    manquants = [c for c in CHAMPS_OBLIGATOIRES if c not in ev]
    if manquants: raise ValueError(f'champs manquants: {manquants}')
    if ev['side_candidate'] not in ('buy', 'sell'): raise ValueError('side_candidate doit etre buy/sell')
    if abs(ev['entry_mid'] - (ev['entry_bid'] + ev['entry_ask']) / 2) > 1e-9: raise ValueError('entry_mid incoherent')
    if abs(ev['spread'] - (ev['entry_ask'] - ev['entry_bid'])) > 1e-9: raise ValueError('spread incoherent (ask-bid apres ffill)')
    if ev['primary_params_hash'] != hash_params(json.loads(ev['primary_params_json'])): raise ValueError('primary_params_hash incoherent')
