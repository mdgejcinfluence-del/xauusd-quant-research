#!/usr/bin/env python3
"""MA-055: sanity check HFM (diagnostic, novembre non vierge):
cycles S3 x P1 de MA-054 par mois et par session."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_055')
C = pd.read_csv('docs/checkpoints/MA_054/inventory_cycles.csv', parse_dates=['debut'])
S = C[(C.univers == 'S3_excursions') & (C.politique == 'P1_iroharo_like')].copy()
S['mois'] = S.debut.dt.strftime('%Y-%m'); S['session'] = pd.cut(S.debut.dt.hour, [0, 7, 12, 17, 24], labels=['nuit', 'matin', 'overlap', 'soir'])
A = S.groupby(['mois', 'session'], observed=True).agg(cycles=('pnl_usd_lot001', 'size'), expectancy=('pnl_usd_lot001', 'mean'), hard_stops=('motif', lambda m: (m == 'HARD_STOP').sum())).round(3)
A.to_csv(O / 'hfm_sanity_by_session.csv'); print(A.to_string())
