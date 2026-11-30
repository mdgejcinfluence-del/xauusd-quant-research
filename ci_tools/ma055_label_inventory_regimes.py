#!/usr/bin/env python3
"""MA-055: sonde d'inventaire figee P1 (MA-054) sur chaque journee,
seeds = excursions contraires (|distance EMA20| >= 3 USD a la minute),
cycles etiquetes par leur issue et leur regime de depart."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma055_build_regime_dataset import charger_jour, features_minutes
from ma054_inventory_policy_engine import simuler
SRC = pathlib.Path('research/MA-EDGE-02/data'); O = pathlib.Path('docs/checkpoints/MA_055')
def main():
    R = pd.read_csv(O / 'regime_minutes.csv', parse_dates=True, index_col=0)
    cycles = []
    for p in sorted(SRC.glob('duka_2026-*.parquet')):
        g = charger_jour(p); g.index = g.index.as_unit('ns'); F = features_minutes(g)
        exc = F[F.distance_ema20.abs() >= 3.0]
        seeds = pd.DataFrame({'time': exc.index, 'side': np.where(exc.distance_ema20 < 0, 'buy', 'sell')})
        g5 = g.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
        C, _ = simuler(g5, seeds, 'P1_iroharo_like')
        if not len(C): continue
        C['jour'] = str(g.index[0].date())
        cycles.append(C); print(p.name, len(seeds), 'seeds ->', len(C), 'cycles')
    C = pd.concat(cycles)
    C['minute_depart'] = C.debut.dt.floor('min')
    C = C.merge(R, left_on='minute_depart', right_index=True, how='left', suffixes=('', '_regime'))
    def etiquette(r):
        if r.motif == 'HARD_STOP' or r.max_floating_dd_usd <= -3.0 or r.n_positions >= 6: return 'DANGEROUS'
        if r.pnl_usd_lot001 > 0 and r.max_floating_dd_usd > -2.0: return 'FAVORABLE'
        return 'NEUTRAL'
    C['regime_label'] = [etiquette(r) for _, r in C.iterrows()]
    C.to_csv(O / 'inventory_probe_cycles.csv', index=False)
    print(C.regime_label.value_counts().to_dict(), '| cycles:', len(C))
if __name__ == '__main__': main()
