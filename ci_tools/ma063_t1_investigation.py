#!/usr/bin/env python3
"""MA-063 Axe G: T1-B-001 et les 188 paniers sous contrefactuels
une-dimension (reference MA-058 inchangee par ailleurs)."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma063_replay_engine import rejouer_p, REF
O = pathlib.Path('docs/checkpoints/MA_063'); O.mkdir(parents=True, exist_ok=True)
VARIANTES = {'reference_MA058': {}, 'hard_stop_50': {'hard': 50.0}, 'hard_stop_70': {'hard': 70.0},
             'sans_hard_stop': {'hard': None}, 'max_positions_6': {'max_pos': 6},
             'grille_4.5': {'grid': 4.5}, 'age_12h': {'age_s': 43200}}
def main():
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index; tsec = temps.astype('int64').to_numpy() // 10**9
    B = pd.read_csv('docs/checkpoints/MA_058/trader003_baskets_normalized.csv', parse_dates=['open_first'])
    lignes, journal_t1 = [], []
    for nom, modif in VARIANTES.items():
        cfg = {**REF, **modif}
        for _, b in B.iterrows():
            i0 = int(np.searchsorted(tsec, pd.Timestamp(b.open_first).timestamp()))
            if i0 >= len(G): continue
            r, log = rejouer_p(bid, ask, tsec, temps, i0, 1 if b.side == 'buy' else -1, cfg)
            lignes.append({'variante': nom, 'basket_id': b.basket_id, **r})
            if b.basket_id == 'T1-B-001':
                journal_t1 += [{'variante': nom, 'evenement': e, 'time': str(t), 'prix': round(p, 3), 'profondeur': d} for e, t, p, d in log]
    R = pd.DataFrame(lignes); R.to_csv(O / 't1_counterfactual_baskets.csv', index=False)
    pd.DataFrame(journal_t1).to_csv(O / 't1_b001_decision_log.csv', index=False)
    S = R.groupby('variante').agg(paniers=('pnl_par_unite', 'size'), somme_par_unite=('pnl_par_unite', 'sum'),
          expectancy=('pnl_par_unite', 'mean'), pire=('pnl_par_unite', 'min'), hard_stops=('motif', lambda m: (m == 'HARD_STOP').sum())).round(3)
    S.to_csv(O / 't1_counterfactual_summary.csv'); print(S.to_string())
    print(R[R.basket_id == 'T1-B-001'][['variante', 'n_positions', 'pnl_par_unite', 'max_floating_dd_usd', 'motif', 'duree_min']].round(2).to_string())
if __name__ == '__main__': main()
