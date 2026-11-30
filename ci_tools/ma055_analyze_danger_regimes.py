#!/usr/bin/env python3
"""MA-055: comparaison des distributions de regime par label."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_055')
C = pd.read_csv(O / 'inventory_probe_cycles.csv')
cols = ['directional_efficiency_60m', 'trend_strength_60m', 'range_15m', 'autocorr_1m_60', 'sign_flip_rate_60', 'vol_percentile_expanding', 'cost_range_ratio', 'hour']
A = C.groupby('regime_label')[cols].median().round(3)
A.to_csv(O / 'regime_label_medians.csv'); print(A.to_string())
dang = C[C.regime_label == 'DANGEROUS']
print('part des cycles dangereux precedes d une efficiency60 > 0,5:', round((dang.directional_efficiency_60m > 0.5).mean() * 100, 1), '%')
