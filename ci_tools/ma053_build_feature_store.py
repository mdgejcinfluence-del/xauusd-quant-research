#!/usr/bin/env python3
"""MA-053 Composant C: construction du feature store point-in-time.
Garantie testee: feature_timestamp <= event_timestamp pour chaque ligne."""
import pathlib
import pandas as pd
import sys
sys.path.insert(0, 'ci_tools')
from ma053_feature_registry import calculer_features, exporter_registre

def construire(evenements: pd.DataFrame, grille: pd.DataFrame):
    lignes = []
    for _, e in evenements.iterrows():
        ts = pd.Timestamp(e.ts_event)
        feats, fts = calculer_features(grille, ts)
        assert fts <= ts, 'FUITE: feature posterieure a l evenement'
        lignes.append({'event_id': e.event_id, 'feature_timestamp': fts, **feats})
    return pd.DataFrame(lignes)
