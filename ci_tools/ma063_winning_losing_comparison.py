#!/usr/bin/env python3
"""MA-063 Axes B/C: environnement pre-entree des candidats
gagnants contre perdants (outcome moteur), globalement puis
apparie par tercile de volatilite et par profondeur
d'excursion; asymetrie BUY/SELL (piste autonome J)."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_063')
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T = T[~T.ambigu].dropna(subset=['vol_15m']).copy()
T['pnl_total'] = T.engine_pnl_par_unite * T.engine_depth * 0.01
T['resultat'] = np.where(T.pnl_total > 0, 'gagnant', 'perdant')
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour']
A = T.groupby('resultat')[FEAT].median(numeric_only=True).round(3); A.to_csv(O / 'winners_losers_medians.csv'); print(A.to_string())
dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]
q = dev.range_15m.quantile([1/3, 2/3]); T['tercile_vol'] = np.where(T.range_15m <= q.iloc[0], 'basse', np.where(T.range_15m <= q.iloc[1], 'moyenne', 'elevee'))
for terc, d in T.groupby('tercile_vol'):
    g = d[d.resultat == 'gagnant']; l = d[d.resultat == 'perdant']
    print(terc, 'n_gagnants', len(g), 'n_perdants', len(l), '| exp gagnants+perdants:', round(d.pnl_total.mean(), 4),
          '| mediane range gagnants/perdants:', round(g.range_15m.median(), 2), round(l.range_15m.median(), 2) if len(l) else None)
print('--- asymetrie BUY/SELL (piste autonome)')
for cote, d in T.groupby('side_candidate'):
    print(cote, 'candidats', len(d), 'expectancy totale', round(d.pnl_total.mean(), 4), 'hard_stop_pct', round((d.engine_motif == 'HARD_STOP').mean() * 100, 2))
print('--- par famille et resultat (profondeur excursion)')
T['excursion'] = pd.cut(T.dist_ema_oriente, [-30, -6, -3, 3, 30], labels=['profonde', 'moyenne', 'faible', 'contre_sens'])
print(T.groupby(['excursion', 'resultat'], observed=True).size().to_dict())
