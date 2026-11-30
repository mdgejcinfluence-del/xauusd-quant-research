import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ma053_feature_registry import calculer_features

def grille(n=2000, graine=1):
    rng = np.random.default_rng(graine)
    idx = pd.date_range('2026-09-24 08:00', periods=n, freq='1s')
    mid = 4000 + np.cumsum(rng.normal(0, 0.05, n))
    G = pd.DataFrame({'bid': mid - 0.17, 'ask': mid + 0.17}, index=idx)
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    return G

def test_features_inchangees_si_futur_modifie():
    G = grille(); ts = G.index[1500]
    f1, fts1 = calculer_features(G, ts)
    G2 = G.copy(); G2.loc[G2.index > ts, 'mid'] = 9999.0  # futur corrompu
    f2, fts2 = calculer_features(G2, ts)
    assert fts1 <= ts and fts2 <= ts
    assert f1 == f2, 'une feature a lu le futur'
