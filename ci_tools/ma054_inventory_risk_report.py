#!/usr/bin/env python3
"""MA-054: rapport risque — queues et drawdown flottant par univers."""
import pandas as pd
C = pd.read_csv('docs/checkpoints/MA_054/inventory_cycles.csv')
print(C.groupby(['univers', 'politique']).agg(pire=('pnl_usd_lot001', 'min'), dd=('max_floating_dd_usd', 'min'), stops=('motif', lambda m: (m == 'HARD_STOP').sum())).round(2).to_string())
