#!/usr/bin/env python3
"""MA-059: univers de candidats controle sur grille 1 s HFM:
S1 (retournement MA-050), C1 (breakout MA-051), S3 (cloture M1
extreme MA-050), BURST (range 60 s >= 3 USD dans le sens du
mouvement, cooldown 15 min). Aucun parametre nouveau libre."""
import hashlib, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059'); O.mkdir(parents=True, exist_ok=True)
def charger_candidats():
    E50 = pd.read_csv('/tmp/ma050/events.csv', parse_dates=['time'])
    E51 = pd.read_csv('/tmp/ma051/events.csv', parse_dates=['time'])
    C = pd.concat([E50[E50.famille.isin(['S1', 'S3'])][['time', 'side', 'famille']],
                   E51[E51.famille.isin(['C1', 'C2'])][['time', 'side', 'famille']]]).rename(columns={'time': 'ts_candidate', 'side': 'side_candidate', 'famille': 'family'})
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet'); mid = G.mid
    mv60 = mid - mid.shift(60); rg60 = mid.rolling(60).max() - mid.rolling(60).min()
    burst, dernier = [], {}
    idx = G.index; m = mv60.to_numpy(); r = rg60.to_numpy()
    for i in range(61, len(G)):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(m[i]) or r[i] < 3.0 or abs(m[i]) < 2.0: continue
        cote = 'buy' if m[i] > 0 else 'sell'
        if cote in dernier and (t - dernier[cote]).total_seconds() < 900: continue
        dernier[cote] = t; burst.append({'ts_candidate': t, 'side_candidate': cote, 'family': 'BURST'})
    C = pd.concat([C, pd.DataFrame(burst)]).sort_values('ts_candidate')
    C = C[(C.ts_candidate.dt.hour >= 4) & (C.ts_candidate.dt.hour < 20)].reset_index(drop=True)
    C['candidate_id'] = ['CAND-%05d' % k for k in range(len(C))]
    C['params_hash'] = hashlib.sha256(b'MA059-universe-v2-S1-C1-C2-S3-BURST').hexdigest()[:12]
    return C
if __name__ == '__main__':
    C = charger_candidats(); C.to_csv(O / 'candidate_entry_universe.csv', index=False)
    print(C.family.value_counts().to_dict(), '| total:', len(C))
