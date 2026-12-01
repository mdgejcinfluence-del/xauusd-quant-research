#!/usr/bin/env python3
"""MA-059: features point-in-time (passe uniquement) pour chaque
candidat, sur grille 1 s: retours, bounce/drop, distance EMA,
ranges, spread, session, seconde de minute."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059')
def calculer_features(G, C):
    mid = G.mid; bid, ask = G.bid, G.ask
    ema20 = mid.ewm(span=20, adjust=False).mean()
    F = pd.DataFrame(index=G.index)
    for h in (5, 15, 30, 60): F[f'ret_{h}s'] = mid - mid.shift(h)
    F['bounce_5m'] = mid - mid.rolling(300).min(); F['drop_5m'] = mid.rolling(300).max() - mid
    F['range_15m'] = mid.rolling(900).max() - mid.rolling(900).min()
    F['range_5m'] = mid.rolling(300).max() - mid.rolling(300).min()
    F['dist_ema20'] = mid - ema20; F['spread'] = ask - bid
    F['vol_15m'] = mid.diff().rolling(900).std()
    tsec = G.index.astype('int64').to_numpy() // 10**9
    pos = np.searchsorted(tsec, (pd.to_datetime(C.ts_candidate).astype('datetime64[ns]').astype('int64').to_numpy() // 10**9))
    X = F.iloc[np.clip(pos, 0, len(F) - 1)].reset_index(drop=True)
    X.insert(0, 'candidate_id', C.candidate_id.values); X['hour'] = C.ts_candidate.dt.hour.values
    X['seconde'] = C.ts_candidate.dt.second.values
    sens = np.where(C.side_candidate == 'buy', 1, -1)
    X['bounce_orientee'] = np.where(sens > 0, X.bounce_5m, X.drop_5m)
    X['ret_60s_oriente'] = X.ret_60s * sens; X['dist_ema_oriente'] = X.dist_ema20 * sens
    X['signe'] = sens
    return X
if __name__ == '__main__':
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet'); C = pd.read_csv(O / 'candidate_entry_universe.csv', parse_dates=['ts_candidate'])
    X = calculer_features(G, C); X.to_csv(O / 'entry_detection_features.csv', index=False); print('features:', X.shape)
