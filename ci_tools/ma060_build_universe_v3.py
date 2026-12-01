#!/usr/bin/env python3
"""MA-060 Axe B: famille DENSE_EXCURSION — representation par ETAT
(pas par evenement): chaque minute, si le prix est en excursion
contraire persistante (distance EMA20 orientee <= -2,0 USD et
retour 15 min oriente <= -4,0 USD, seuils lus sur les medianes
dev de l Axe A), un candidat contraire est propose. Cooldown
5 min par cote. Objectif: couvrir les seeds qui surviennent
entre les evenements, en controlant le nombre de candidats."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_060')
def construire_dense(G):
    mid = G.mid
    ema = mid.ewm(span=1200, adjust=False).mean()
    dist = mid - ema; ret15 = mid - mid.shift(900)
    lignes, dernier = [], {}
    idx = G.index; d = dist.to_numpy(); r = ret15.to_numpy()
    for i in range(901, len(G)):
        t = idx[i]
        if t.second != 0 or not (4 <= t.hour < 20) or np.isnan(d[i]) or np.isnan(r[i]): continue
        cote = None
        if d[i] <= -2.0 and r[i] <= -4.0: cote = 'buy'
        elif d[i] >= 2.0 and r[i] >= 4.0: cote = 'sell'
        if cote is None: continue
        if cote in dernier and (t - dernier[cote]).total_seconds() < 300: continue
        dernier[cote] = t; lignes.append({'ts_candidate': t, 'side_candidate': cote, 'family': 'DENSE_EXCURSION'})
    D = pd.DataFrame(lignes); D['candidate_id'] = ['DENSE-%05d' % k for k in range(len(D))]
    return D
if __name__ == '__main__':
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet')
    D = construire_dense(G); D.to_csv(O / 'dense_excursion_candidates.csv', index=False)
    print('candidats DENSE_EXCURSION:', len(D), '| par jour ~', round(len(D) / 44, 1))
