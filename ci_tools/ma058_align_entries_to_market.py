#!/usr/bin/env python3
"""MA-058 etape 2: alignement des entrees aux cotations HFM (grille
1 s): ecart entre open_price du statement et prix executable
(BUY=Ask, SELL=Bid) a open_time. Classes: alignee <=1,0 USD,
approximative <=3,0, non_verifiable au-dela ou hors couverture."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058')
G = pd.read_parquet('/tmp/ma050/grid1s.parquet')
tsec = G.index.astype('int64').to_numpy() // 10**9; bid = G.bid.to_numpy(); ask = G.ask.to_numpy()
N = pd.read_csv(O / 'trader003_entries_normalized.csv', parse_dates=['open_time'])
lignes = []
for _, r in N.iterrows():
    i = int(np.searchsorted(tsec, r.open_time.timestamp()))
    if i >= len(G) or abs(tsec[i] - r.open_time.timestamp()) > 5:
        lignes.append({**r.to_dict(), 'prix_executable': None, 'ecart_usd': None, 'alignment_status': 'NON_VERIFIABLE_hors_couverture'}); continue
    px = ask[i] if r.side == 'buy' else bid[i]; ec = abs(px - r.open_price)
    lignes.append({**r.to_dict(), 'prix_executable': round(float(px), 3), 'ecart_usd': round(float(ec), 3),
                   'alignment_status': 'ALIGNEE' if ec <= 1.0 else ('APPROXIMATIVE' if ec <= 3.0 else 'NON_VERIFIABLE_ecart')})
A = pd.DataFrame(lignes); A.to_csv(O / 'trader003_market_alignment.csv', index=False)
print(A.alignment_status.value_counts().to_dict()); print('ecart median (alignees):', A[A.alignment_status == 'ALIGNEE'].ecart_usd.median())
