#!/usr/bin/env python3
"""MA-059: outcome du moteur M1 fige pour chaque candidat
(replay isole, meme fonction que MA-058). Labels historiques
uniquement: engine_positive / dangerous / neutral."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma058_forced_entry_replay import rejouer, CONFIGS
O = pathlib.Path('docs/checkpoints/MA_059')
def etiqueter(G5, C):
    bid, ask = G5.bid.to_numpy(), G5.ask.to_numpy(); temps = G5.index; tsec = temps.astype('int64').to_numpy() // 10**9
    lignes = []
    for _, c in C.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 >= len(G5): continue
        s = 1 if c.side_candidate == 'buy' else -1
        r, _ = rejouer(bid, ask, tsec, temps, i, s, CONFIGS['M1_iroharo_like'], c.candidate_id, 'M1')
        lab = 'engine_positive' if r['pnl_par_unite_usd_prix'] > 0 else ('engine_dangerous' if r['motif'] == 'HARD_STOP' or r['pnl_par_unite_usd_prix'] <= -3 else 'engine_neutral')
        lignes.append({'candidate_id': c.candidate_id, 'engine_pnl_par_unite': round(r['pnl_par_unite_usd_prix'], 4),
                       'engine_motif': r['motif'], 'engine_depth': r['n_positions'], 'engine_dd': round(r['max_floating_dd_usd'], 3),
                       'engine_duree_min': round(r['duree_min'], 1), 'engine_label': lab})
    return pd.DataFrame(lignes)
if __name__ == '__main__':
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    C = pd.read_csv(O / 'candidate_entry_universe.csv', parse_dates=['ts_candidate'])
    L = etiqueter(G, C); L.to_csv(O / 'engine_outcome_labels.csv', index=False)
    print(L.engine_label.value_counts().to_dict(), '| expectancy tous candidats:', round(L.engine_pnl_par_unite.mean(), 4))
