#!/usr/bin/env python3
"""MA-045: audit des premieres entrees reelles non detectees (+-15 min)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_045')
L = pd.read_csv(O / 'hfm_m1_label_features.csv', parse_dates=['open_time_first'])
S = pd.read_csv(O / 'reversal_signals_hfm.csv', parse_dates=['time'])
F = pd.read_parquet(O / 'hfm_m1_features.parquet')
manquees = []
for _, r in L.iterrows():
    m = S[(S.side == r.side) & (abs((S.time - r.open_time_first).dt.total_seconds()) <= 900)]
    if len(m): continue
    raisons = []
    if abs(r.zscore_20) < 1.6 or abs(r.distance_to_ema_20) < 2.5: raisons.append('pas_de_sur_extension_selon_M1')
    if (r.return_3m if r.side == 'buy' else -r.return_3m) <= 0:
        t = r.open_time_first.floor('min')
        if t in F.index and ((F.loc[t].return_3m > 0) if r.side == 'buy' else (F.loc[t].return_3m < 0)):
            raisons.append('retournement_visible_seulement_dans_la_bougie_courante')
        else: raisons.append('pas_de_retournement_3m')
    if not (4 <= r.hour < 20): raisons.append('session_hors_04_20')
    if not raisons: raisons.append('sur_extension_et_retournement_presents_mais_aucun_signal_dans_la_fenetre (cooldown ou enchainement)')
    manquees.append({'basket_id': r.basket_id, 'T': r.flow_id, 'side': r.side, 'open_time_first': r.open_time_first,
                     'n_positions_final': r.n_positions_final, 'basket_depth_class': r.basket_depth_class,
                     'zscore_20': r.zscore_20, 'return_3m': r.return_3m, 'distance_to_ema_20': r.distance_to_ema_20,
                     'session': f"{int(r.hour)}h", 'raisons_probables': ';'.join(raisons)})
M = pd.DataFrame(manquees); M.to_csv(O / 'missed_real_entries_audit.csv', index=False)
print(f"entrees manquees: {len(M)}/188"); print(M.raisons_probables.str.split(';').explode().value_counts().to_dict())
