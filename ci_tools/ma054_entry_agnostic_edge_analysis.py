#!/usr/bin/env python3
"""MA-054: analyse entry-agnostic — compare P1 entre univers et
contre P5; un edge de gestion exigerait P1 > P5 partout et
signaux > aleatoire hors dispersion des seeds."""
import pandas as pd
R = pd.read_csv('docs/checkpoints/MA_054/inventory_backtest_results.csv')
s0 = R[R.univers.str.startswith('S0')]
print('S0 aleatoire PF par periode:\n', s0.groupby('periode').profit_factor.agg(['min', 'median', 'max']).round(3).to_string())
print('\nP1 vs P5 (validation):\n', R[R.periode == 'valid'].pivot_table(index='univers', columns='politique', values='profit_factor').round(3).to_string())
