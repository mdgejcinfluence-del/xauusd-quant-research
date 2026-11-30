#!/usr/bin/env python3
"""Etape A: atlas post-signal — MFE/MAE executables, temps, proba
TP avant SL, par famille et periode, horizons 60/300/900 s."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma057_engine import charger, Marche, simuler_trade, O
G, E = charger(); M = Marche(G)
lignes = []
for _, e in E.iterrows():
    s = 1 if e.side == 'buy' else -1; i = M.i_de(e.time)
    if i + 901 >= len(M.bid): continue
    px = M.entree(i, s); periode = 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'
    for H in (60, 300, 900):
        sorties = M.bid[i:i + H + 1] if s > 0 else M.ask[i:i + H + 1]
        pnl = (sorties - px) * s
        lignes.append({'famille': e.famille, 'periode': periode, 'horizon_s': H,
                       'mfe': pnl.max(), 'mae': pnl.min(), 't_mfe_s': int(pnl.argmax()), 't_mae_s': int(pnl.argmin()),
                       'pnl_fin': pnl[-1], 'spread_signal': M.spread[i]})
A = pd.DataFrame(lignes)
res = simuler_trade
A.to_csv(O / 'post_signal_paths_raw.csv', index=False)
agg = A.groupby(['famille', 'periode', 'horizon_s']).agg(evenements=('mfe', 'size'), mfe_med=('mfe', 'median'), mfe_q75=('mfe', lambda x: x.quantile(.75)),
        mae_med=('mae', 'median'), mae_q25=('mae', lambda x: x.quantile(.25)), t_mfe_med=('t_mfe_s', 'median'), pnl_fin_med=('pnl_fin', 'median'), spread_med=('spread_signal', 'median')).round(3)
agg.to_csv(O / 'post_signal_path_atlas.csv'); print(agg.to_string())
