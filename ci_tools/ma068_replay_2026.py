#!/usr/bin/env python3
"""MA-068 Phase 6: rejeu sequentiel P1/A4/A5/A6 (moteur gele
MA-066 importe tel quel) sur prix reconstruits R1: mid externe
+/- spread HFM par heure (central=mediane, prudent=p75,
defavorable=p95). Score/seuils/modes figes du dev HFM.
Aucune recalibration."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from sklearn.linear_model import LogisticRegression
from ma066_cost_aware_allocation import rejouer
O = pathlib.Path('docs/checkpoints/MA_068'); TMP = pathlib.Path('/tmp/ma068')
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
SCEN_F = [0, 0.005, 0.01, 0.02, 0.05]
def arrivages(D, G):
    tsec = G.index.astype('int64').to_numpy() // 10**9; a = {}
    for idx, c in D.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 < len(G): a.setdefault(i, []).append((idx, c))
    return a
def main():
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT)
    dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    q1, q2 = np.quantile(m.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
    v1, v2 = dev.vol_15m.quantile([1/3, 2/3]).iloc[0], dev.vol_15m.quantile([1/3, 2/3]).iloc[1]
    spread_med = float(dev.spread.median())
    tab = pd.read_csv('docs/checkpoints/MA_066/dev_friction_table.csv')
    modes = {r.classe: ('MODE1' if r.friction_rupture_dev >= 0.01 else ('MODE2' if r.friction_rupture_dev >= 0.005 else 'MODE3')) for r in tab.itertuples()}
    C = pd.read_csv(TMP / 'candidates_ext.csv', parse_dates=['ts_candidate']).dropna(subset=FEAT).reset_index(drop=True)
    sc = m.predict_proba((C[FEAT] - mu) / sd)[:, 1]
    C['classe'] = np.where(sc >= q2, 'haute', np.where(sc <= q1, 'faible', 'moyenne'))
    C['tercile_vol'] = np.where(C.vol_15m <= v1, 'basse', np.where(C.vol_15m <= v2, 'moyenne', 'elevee'))
    modele = json.loads((O / 'hfm_spread_model.json').read_text())['par_heure']
    grids = {}
    for mm in range(1, 10):
        g = pd.read_parquet(TMP / f'ext_grid_2026-{mm:02d}.parquet')
        grids[mm] = g.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    fermes_tous, resultats = [], []
    for scen, k in [('central', 0), ('prudent', 1), ('defavorable', 2)]:
        for mm in range(1, 10):
            g5 = grids[mm].copy(); mid5 = (g5.bid + g5.ask) / 2
            sp = pd.Series([modele[str(hh)][k] for hh in g5.index.hour], index=g5.index)
            g5['bid'] = mid5 - sp / 2; g5['ask'] = mid5 + sp / 2
            Cm = C[C.ts_candidate.dt.month == mm].reset_index(drop=True)
            if not len(Cm): continue
            arr = arrivages(Cm, g5)
            for nom in ['P1', 'A4', 'A5', 'A6']:
                F, meta = rejouer(g5, arr, nom, spread_med, modes)
                if not len(F): continue
                F['scenario'] = scen; F['mois'] = f'2026-{mm:02d}'; fermes_tous.append(F)
                pnl = F.pnl_usd; gp, gn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum(); posp = float((F.n_positions * F.w).sum())
                r = {'scenario': scen, 'mois': f'2026-{mm:02d}', 'politique': nom, 'candidats': len(Cm), 'paniers': len(F),
                     'pnl_brut_simule': meta['pnl'], 'pf': round(gp / gn, 3) if gn > 0 else None, 'max_dd': meta['max_dd'],
                     'positions_ponderees': round(posp, 1), 'friction_rupture': round(meta['pnl'] / posp, 4) if posp else None,
                     'ajouts_gagnants': meta['ajouts'], 'buy_pnl': round(F[F.side == 'buy'].pnl_usd.sum(), 2), 'sell_pnl': round(F[F.side == 'sell'].pnl_usd.sum(), 2),
                     'pire_panier': round(pnl.min(), 2), 'exposition_max': meta['max_exp']}
                for f in SCEN_F[1:]: r[f'pnl_net_f{f}'] = round(meta['pnl'] - f * posp, 2)
                resultats.append(r); print(r, flush=True)
    R = pd.DataFrame(resultats); R.to_csv(O / 'REPLAY_RESULTS.csv', index=False)
    pd.concat(fermes_tous).to_csv(O / 'replay_closed_baskets.csv', index=False)
    M = R[R.scenario == 'central'].copy(); M.to_csv(O / 'MONTHLY_RESULTS.csv', index=False)
    seg = {'2026-01/02': ['2026-01', '2026-02'], '2026-03/04': ['2026-03', '2026-04'], '2026-05/06': ['2026-05', '2026-06'], '2026-07/08': ['2026-07', '2026-08'], '2026-09': ['2026-09']}
    lignes = []
    for sname, ms in seg.items():
        for (scen, nom), g in R[R.mois.isin(ms)].groupby(['scenario', 'politique']):
            lignes.append({'segment': sname, 'scenario': scen, 'politique': nom, 'pnl': round(g.pnl_brut_simule.sum(), 2),
                           'paniers': int(g.paniers.sum()), 'pnl_net_f001': round(g.pnl_brut_simule.sum() - 0.01 * g.positions_ponderees.sum(), 2),
                           'pnl_net_f005': round(g.pnl_brut_simule.sum() - 0.05 * g.positions_ponderees.sum(), 2)})
    pd.DataFrame(lignes).to_csv(O / 'SEGMENT_RESULTS.csv', index=False)
    lignes = []
    for (scen, nom), g in R[R.mois != '2026-09'].groupby(['scenario', 'politique']):
        posp = g.positions_ponderees.sum()
        lignes.append({'scenario': scen, 'politique': nom, 'periode': '2026-01 a 08 (externe reconstruit)',
                       **{f'pnl_net_f{f}': round(g.pnl_brut_simule.sum() - f * posp, 2) for f in SCEN_F},
                       'friction_rupture': round(g.pnl_brut_simule.sum() / posp, 4) if posp else None})
    pd.DataFrame(lignes).to_csv(O / 'FRICTION_SENSITIVITY.csv', index=False)
if __name__ == '__main__': main()
