#!/usr/bin/env python3
"""MA-063 Axe F: gestion adaptative selon le score de qualite
(modele MA-059 reentraine sur dev, seuils terciles dev).
Politiques test, refus comptes a zero: A reference partout;
B faible protege; C haute laisse courir; D refus des faibles;
E = C haute + reference moyenne + refus faible; random meme
taux de refus que D. PnL total uniquement."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma063_replay_engine import rejouer_p, REF
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_063')
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
PROTEGE = {**REF, 'max_pos': 3, 'hard': 20.0, 'age_s': 21600}
LAISSE_COURIR = {**REF, 'edges': (2.4, 2.0, 0.8), 'hard': 50.0}
def main():
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT).reset_index(drop=True)
    dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]; test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')].copy()
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    test['score'] = m.predict_proba((test[FEAT] - mu) / sd)[:, 1]
    qs = np.quantile(m.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
    test['classe'] = np.where(test.score >= qs[1], 'haute', np.where(test.score <= qs[0], 'faible', 'moyenne'))
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index; tsec = temps.astype('int64').to_numpy() // 10**9
    rng = np.random.default_rng(4); test['refus_random'] = rng.random(len(test)) < (test.classe == 'faible').mean()
    def politique(nom, c):
        if nom == 'A_reference': return REF
        if nom == 'B_protege': return PROTEGE if c == 'faible' else REF
        if nom == 'C_laisse_courir': return LAISSE_COURIR if c == 'haute' else REF
        if nom == 'D_refus_faible': return None if c == 'faible' else REF
        if nom == 'E_combinee': return None if c == 'faible' else (LAISSE_COURIR if c == 'haute' else REF)
        if nom == 'random_refus': return 'RANDOM'
    lignes = []
    for _, c in test.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 >= len(G): continue
        s = 1 if c.side_candidate == 'buy' else -1
        for nom in ['A_reference', 'B_protege', 'C_laisse_courir', 'D_refus_faible', 'E_combinee', 'random_refus']:
            cfg = politique(nom, c.classe)
            if cfg is None: lignes.append({'politique': nom, 'pnl_total': 0.0, 'hard_stop': 0, 'refuse': 1}); continue
            if cfg == 'RANDOM':
                if c.refus_random: lignes.append({'politique': nom, 'pnl_total': 0.0, 'hard_stop': 0, 'refuse': 1}); continue
                cfg = REF
            r, _ = rejouer_p(bid, ask, tsec, temps, i, s, cfg)
            lignes.append({'politique': nom, 'pnl_total': r['pnl_usd_lot001'], 'hard_stop': int(r['motif'] == 'HARD_STOP'), 'refuse': 0})
    R = pd.DataFrame(lignes)
    S = R.groupby('politique').agg(candidats=('pnl_total', 'size'), expectancy_totale=('pnl_total', 'mean'),
          somme=('pnl_total', 'sum'), hard_stop_pct=('hard_stop', lambda x: round(x.mean() * 100, 2)), refus=('refuse', 'sum')).round(4)
    S.to_csv(O / 'adaptive_management_results.csv'); print(S.to_string())
if __name__ == '__main__': main()
