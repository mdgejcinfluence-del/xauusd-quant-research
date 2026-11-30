#!/usr/bin/env python3
"""MA-058 etape 0: inventaire des donnees TRADER_003 du depot.
Source primaire: statement HTML du compte (hors depot, jamais
commite); source de travail deja verifiee en MA-040:
trade_ledger.csv (374 positions, identite PnL verifiee 374/374)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058'); O.mkdir(parents=True, exist_ok=True)
L = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv')
B = pd.read_csv('docs/checkpoints/MA_043/basket_reconstruction.csv')
print('positions statement:', len(L), '| periode:', L.open_time.min(), '->', L.close_time.max())
print('sens:', L.type.value_counts().to_dict(), '| profit total (unites statement):', round(L.profit.sum(), 2))
print('paniers MA-043:', len(B), '| flux:', B.flow_id.value_counts().to_dict())
print('SL/TP non nuls:', int(((L.sl != 0) | (L.tp != 0)).sum()), '| commissions:', L.commission.abs().sum(), '| swaps:', L.swap.abs().sum())
