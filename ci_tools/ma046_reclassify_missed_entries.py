#!/usr/bin/env python3
"""MA-046: reclassification des 70 entrees manquees de MA-045 (A-F)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_046')
EV = pd.read_csv(O / 'event_price_feature_audit.csv', parse_dates=['open_time_first']).set_index('basket_id')
M = pd.read_csv('docs/checkpoints/MA_045/missed_real_entries_audit.csv', parse_dates=['open_time_first'])
lignes = []
for _, r in M.iterrows():
    e = EV.loc[r.basket_id]
    prev_ext, ev_ext = e.prev_ext_sens >= 1.6, e.event_ext_sens >= 1.6
    prev_ret, ev_ret = (e.prev_return_3m if r.side == 'buy' else -e.prev_return_3m) > 0, e.event_ret3_sens > 0
    if not prev_ext and ev_ext: classe = 'A. previous-bar non extensionne, event-price extensionne'
    elif not prev_ret and ev_ret: classe = 'B. previous-bar non retourne, event-price retourne'
    elif not ev_ext and not ev_ret: classe = 'D. entree faible sans extension meme au prix d entree'
    elif ev_ext and ev_ret: classe = 'C. extension visible seulement dans la bougie courante'
    else: classe = 'F. autre'
    lignes.append({'basket_id': r.basket_id, 'T': r['T'], 'side': r.side, 'open_time_first': r.open_time_first,
                   'classe_MA046': classe, 'prev_z_sens': round(e.prev_ext_sens, 2), 'event_z_sens': round(e.event_ext_sens, 2),
                   'event_ret3_sens_usd': round(e.event_ret3_sens, 3), 'n_positions_final': r.n_positions_final})
R = pd.DataFrame(lignes); R.to_csv(O / 'missed_entries_event_price_reclassification.csv', index=False)
print(R.classe_MA046.value_counts().to_dict())
