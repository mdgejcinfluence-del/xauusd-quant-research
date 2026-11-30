#!/usr/bin/env python3
"""MA-046: features au prix exact d'entree (snapshot evenementiel).
Contexte historique: bougies M1 cloturees avant l'entree uniquement.
Le prix courant est le prix d'entree observe du statement: il sert a
decrire le declenchement reel, jamais a entrainer un seuil cache."""
import pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_046'); O.mkdir(parents=True, exist_ok=True)
F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first', 'close_time_last_serveur'])
L = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_label_features.csv', parse_dates=['open_time_first'])
prev = L.set_index('basket_id')
lignes = []
for _, r in E.iterrows():
    t = r.open_time_first.floor('min') - pd.Timedelta(minutes=1)
    if t not in F.index: continue
    f = F.loc[t]; px = r.open_price_first
    sig = f.realized_vol_60m
    lignes.append({'basket_id': r.basket_id, 'flow_id': r.flow_id, 'side': r.side,
                   'open_time_first': r.open_time_first, 'entry_price': px,
                   'n_positions_final': r.n_positions_final, 'basket_depth_class': r.basket_depth_class,
                   'event_distance_to_ema20': px - f.ema_20, 'event_distance_to_ema60': px - f.ema_60,
                   'event_zscore20': (px - f.ema_20) / sig, 'event_zscore60': (px - f.ema_60) / sig,
                   'event_return_1m': px - F.close.iloc[F.index.get_loc(t)],
                   'event_return_3m': px - F.close.iloc[F.index.get_loc(t) - 2],
                   'event_return_5m': px - F.close.iloc[F.index.get_loc(t) - 4],
                   'event_return_15m': px - F.close.iloc[F.index.get_loc(t) - 14],
                   'prev_zscore20': prev.loc[r.basket_id].zscore_20 if r.basket_id in prev.index else np.nan,
                   'prev_return_3m': prev.loc[r.basket_id].return_3m if r.basket_id in prev.index else np.nan})
EV = pd.DataFrame(lignes)
EV['event_ret3_sens'] = np.where(EV.side == 'buy', EV.event_return_3m, -EV.event_return_3m)
EV['event_ext_sens'] = np.where(EV.side == 'buy', -EV.event_zscore20, EV.event_zscore20)
EV['prev_ext_sens'] = np.where(EV.side == 'buy', -EV.prev_zscore20, EV.prev_zscore20)
EV.to_csv(O / 'event_price_feature_audit.csv', index=False)
print(f"{len(EV)} entrees avec features evenementielles")
print('sur-extension event-price (|z|>=1,6):', round((EV.event_ext_sens >= 1.6).mean() * 100, 1), '% contre previous-bar:', round((EV.prev_ext_sens >= 1.6).mean() * 100, 1), '%')
print('retournement event 3m engage:', round((EV.event_ret3_sens > 0).mean() * 100, 1), '%')
