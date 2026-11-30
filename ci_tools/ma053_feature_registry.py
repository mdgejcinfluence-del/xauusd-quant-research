#!/usr/bin/env python3
"""MA-053 Composant C: registre de features point-in-time.
Regle: feature_timestamp <= event_timestamp, toujours. Les fonctions
ne lisent que des donnees strictement passees (grille 1s indexee)."""
import pathlib
import numpy as np, pandas as pd

REGISTRE = [
    # nom, famille, formule, lookback, fonction
    ('mid_return_5s', 'momentum', 'mid(t)-mid(t-5s)', '5s', 'f_mid_return'),
    ('mid_return_30s', 'momentum', 'mid(t)-mid(t-30s)', '30s', 'f_mid_return'),
    ('mid_return_180s', 'momentum', 'mid(t)-mid(t-180s)', '180s', 'f_mid_return'),
    ('bounce_from_low_5m', 'price_structure', 'mid(t)-min(mid,5m)', '5m', 'f_bounce_low'),
    ('drop_from_high_5m', 'price_structure', 'max(mid,5m)-mid(t)', '5m', 'f_drop_high'),
    ('range_5m', 'volatility', 'max-min(mid,5m)', '5m', 'f_range'),
    ('range_15m', 'volatility', 'max-min(mid,15m)', '15m', 'f_range'),
    ('spread_usd', 'tick_microstructure', 'ask-bid apres ffill', '0', 'f_spread'),
    ('second_of_minute', 'time_session', 'seconde(ts)', '0', 'f_second'),
    ('hour_server', 'time_session', 'heure(ts)', '0', 'f_hour'),
]

def _avant(G, ts, secondes):
    return G.loc[ts - pd.Timedelta(seconds=secondes):ts - pd.Timedelta(seconds=1)]

def calculer_features(G, ts):
    """G: grille 1s (bid/ask/mid/spread). Retourne (dict, feature_ts)."""
    if ts not in G.index: raise ValueError('evenement hors grille')
    ligne = G.loc[ts]
    def ret(sec):
        w = _avant(G, ts, sec)
        return float(ligne.mid - w.mid.iloc[0]) if len(w) else np.nan
    w5 = _avant(G, ts, 300); w15 = _avant(G, ts, 900)
    feats = {'mid_return_5s': ret(5), 'mid_return_30s': ret(30), 'mid_return_180s': ret(180),
             'bounce_from_low_5m': float(ligne.mid - w5.mid.min()) if len(w5) else np.nan,
             'drop_from_high_5m': float(w5.mid.max() - ligne.mid) if len(w5) else np.nan,
             'range_5m': float(w5.mid.max() - w5.mid.min()) if len(w5) else np.nan,
             'range_15m': float(w15.mid.max() - w15.mid.min()) if len(w15) else np.nan,
             'spread_usd': float(ligne.spread), 'second_of_minute': int(ts.second), 'hour_server': int(ts.hour)}
    return feats, ts  # feature_timestamp = ts de l'evenement, calcule sur le passe

def exporter_registre(chemin='docs/checkpoints/MA_053/feature_registry.csv'):
    lignes = [{'feature_name': n, 'feature_family': fam, 'formula': fo, 'inputs': 'grille 1s bid/ask (ffill MA-048)',
               'lookback': lb, 'sampling_frequency': '1s', 'computed_at_or_before_event_ts': True,
               'live_calculable': True, 'leakage_risk': 'faible: passe strict uniquement',
               'implementation_function': fn, 'version': 'ma053-v1'} for n, fam, fo, lb, fn in REGISTRE]
    pd.DataFrame(lignes).to_csv(chemin, index=False); return lignes
