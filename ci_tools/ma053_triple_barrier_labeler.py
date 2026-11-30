#!/usr/bin/env python3
"""MA-053 Composant B: Triple-Barrier Labeling complet en prix
executables. BUY: entree Ask, sortie Bid. SELL: entree Bid, sortie Ask.
Labels +1 (TP premier), -1 (SL premier), 0 (barriere verticale).
Conserve MFE/MAE et l'intervalle [label_start_ts, label_end_ts]
indispensable au purging. Aucune lecture economique ici."""
import numpy as np, pandas as pd

def etiqueter_evenement(ts_entree, side, bid, ask, temps, tp_usd, sl_usd, vertical_s,
                        slippage=0.0, commission=0.0):
    """bid/ask/temps: series numpy alignees (grille reguliere ou ticks).
    Retourne un dict de label complet."""
    i0 = int(np.searchsorted(temps, np.datetime64(ts_entree)))
    if i0 >= len(temps): raise ValueError('evenement hors serie')
    s = 1 if side == 'buy' else -1
    entree = (ask[i0] + slippage) if s > 0 else (bid[i0] - slippage)
    px = bid if s > 0 else ask  # prix de sortie executable
    t0 = temps[i0]
    fin = int(np.searchsorted(temps, t0 + np.timedelta64(int(vertical_s), 's')))
    fin = min(max(fin, i0 + 1), len(temps))
    gains = s * (px[i0 + 1:fin + 1] - entree)
    mfe = float(gains.max()) if len(gains) else 0.0
    mae = float(gains.min()) if len(gains) else 0.0
    i_mfe = i0 + 1 + int(gains.argmax()) if len(gains) else i0
    i_mae = i0 + 1 + int(gains.argmin()) if len(gains) else i0
    label, raison, i_sortie = 0, 'vertical_barrier', fin
    touches_tp = np.where(gains >= tp_usd)[0]; touches_sl = np.where(gains <= -sl_usd)[0]
    j_tp = touches_tp[0] if len(touches_tp) else None; j_sl = touches_sl[0] if len(touches_sl) else None
    if j_tp is not None and (j_sl is None or j_tp <= j_sl): label, raison, i_sortie = 1, 'take_profit', i0 + 1 + int(j_tp)
    elif j_sl is not None: label, raison, i_sortie = -1, 'stop_loss', i0 + 1 + int(j_sl)
    sortie = float(px[i_sortie]) - (slippage if s > 0 else -slippage)
    net = s * (sortie - entree) - commission
    return {'label': label, 'label_reason': raison, 'entry_ts': pd.Timestamp(t0), 'exit_ts': pd.Timestamp(temps[i_sortie]),
            'entry_price': float(entree), 'exit_price': float(sortie), 'net_pnl_usd': float(net),
            'gross_pnl_usd': float(s * (px[i_sortie] - entree)), 'costs_usd': float(abs(net - s * (px[i_sortie] - entree))),
            'return_per_risk': float(net / sl_usd) if sl_usd else None,
            'time_to_exit_seconds': float((temps[i_sortie] - t0) / np.timedelta64(1, 's')),
            'mfe_usd': mfe, 'mae_usd': mae,
            'time_to_mfe_seconds': float((temps[i_mfe] - t0) / np.timedelta64(1, 's')),
            'time_to_mae_seconds': float((temps[i_mae] - t0) / np.timedelta64(1, 's')),
            'label_start_ts': pd.Timestamp(t0), 'label_end_ts': pd.Timestamp(temps[i_sortie]),
            'barrier_tp_price': float(entree + s * tp_usd), 'barrier_sl_price': float(entree - s * sl_usd),
            'vertical_barrier_ts': pd.Timestamp(t0 + np.timedelta64(int(vertical_s), 's'))}

def etiqueter_univers(evenements: pd.DataFrame, grille: pd.DataFrame, tp_usd, sl_usd, vertical_s, **kw):
    """grille: DataFrame indexe par temps avec colonnes bid/ask."""
    temps = grille.index.to_numpy(); bid = grille.bid.to_numpy(); ask = grille.ask.to_numpy()
    lignes = []
    for _, e in evenements.iterrows():
        lab = etiqueter_evenement(e.ts_event, e.side_candidate, bid, ask, temps, tp_usd, sl_usd, vertical_s, **kw)
        lignes.append({'event_id': e.event_id, **lab})
    return pd.DataFrame(lignes)
