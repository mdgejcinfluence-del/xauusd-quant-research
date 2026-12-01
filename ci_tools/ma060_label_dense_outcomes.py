#!/usr/bin/env python3
"""MA-060 Axe B: outcome moteur (M1 fige, replay isole) des
candidats DENSE_EXCURSION, en PnL TOTAL convention MA-054."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma059_label_engine_outcomes import etiqueter
O = pathlib.Path('docs/checkpoints/MA_060')
if __name__ == '__main__':
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    D = pd.read_csv(O / 'dense_excursion_candidates.csv', parse_dates=['ts_candidate'])
    L = etiqueter(G, D); L['pnl_total'] = L.engine_pnl_par_unite * L.engine_depth * 0.01
    L = L.merge(D[['candidate_id', 'ts_candidate']], on='candidate_id'); L.to_csv(O / 'dense_outcome_labels.csv', index=False)
    L['periode'] = np.where(pd.to_datetime(L.ts_candidate) < pd.Timestamp('2026-11-01'), 'dev', 'test')
    print(L.groupby('periode').agg(candidats=('pnl_total', 'size'), expectancy_totale=('pnl_total', 'mean'), hard_stops=('engine_motif', lambda m: (m == 'HARD_STOP').sum())).round(4).to_string())
