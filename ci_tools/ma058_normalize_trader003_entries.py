#!/usr/bin/env python3
"""MA-058 etape 1: table normalisee des 374 positions + table des
188 paniers (unite du replay). Compte SUIVEUR en copie
proportionnelle (MA-040): is_copy_account=True, maitre inconnu."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058'); O.mkdir(parents=True, exist_ok=True)
L = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv')
N = pd.DataFrame({
    'trader_position_id': L.ticket, 'source_file': 'MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv (statement HTML DetailedStatement, SHA consigne MA-040)',
    'account_type_if_known': 'compte suiveur (copie proportionnelle, MA-040)', 'symbol': L.item.str.upper(),
    'side': L.type, 'open_time': L.open_time, 'open_price': L.open_price, 'close_time': L.close_time,
    'close_price': L.close_price, 'volume': L.size, 'profit_reported': L.profit, 'commission': L.commission,
    'swap': L.swap, 'metadata': 'flux T' + L.T_code.astype(str) + '; o_id=' + L.o_id.astype(str),
    'is_copy_account': True, 'is_master_account': False,
    'alignment_status': 'a_aligner_etape_2'})
N.to_csv(O / 'trader003_entries_normalized.csv', index=False)
B = pd.read_csv('docs/checkpoints/MA_043/basket_reconstruction.csv')
B.to_csv(O / 'trader003_baskets_normalized.csv', index=False)
print('positions normalisees:', len(N), '| paniers:', len(B))
