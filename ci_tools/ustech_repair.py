#!/usr/bin/env python3
"""Reparation: pour chaque mois USTECH, jours de semaine (hors
feries US declares) sans records -> re-telechargement BID/ASK,
fusion dans BARS1, inventaire mis a jour. Idempotent."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ustech_collect import fetch_jour, O
FERIES = {'2022-01-17','2022-02-21','2022-04-15','2022-05-30','2022-06-20','2022-07-04','2022-09-05','2022-11-24','2022-12-26','2023-01-02','2023-01-16','2023-02-20','2023-04-07','2023-05-29','2023-06-19','2023-07-04','2023-09-04','2023-11-23','2023-12-25','2024-01-01','2024-01-15','2024-02-19','2024-03-29','2024-05-27','2024-06-19','2024-07-04','2024-09-02','2024-11-28','2024-12-25','2025-01-01','2025-01-20','2025-02-17','2025-04-18','2025-05-26','2025-06-19','2025-07-04','2025-09-01','2025-11-27','2025-12-25','2026-01-01','2026-01-19','2026-02-16','2026-04-03','2026-05-25','2026-06-19','2026-07-03'}
TOUS = [f'{a}-{m:02d}' for a in range(2022, 2027) for m in range(1, 13) if '2022-01' <= f'{a}-{m:02d}' <= '2026-08']
for MOIS in TOUS:
    if not (O / f'inventory_USATECH_{MOIS}.json').exists():
        print(MOIS, 'pas encore collecte'); continue
    ip = O / f'inventory_USATECH_{MOIS}.json'; info = json.load(open(ip))
    manquants = [x['jour'] for x in info['inventaire'] if x['bid_records'] == 0 and pd.Timestamp(x['jour']).weekday() < 5 and x['jour'] not in FERIES]
    if not manquants:
        print(MOIS, 'aucun trou'); continue
    ajouts = {'bid': [], 'ask': []}
    for js in manquants:
        jour = pd.Timestamp(js); b, a = fetch_jour('BID', jour), fetch_jour('ASK', jour)
        if b is not None: ajouts['bid'].append(b)
        if a is not None: ajouts['ask'].append(a)
        for x in info['inventaire']:
            if x['jour'] == js:
                x['bid_records'] = 0 if b is None else len(b); x['ask_records'] = 0 if a is None else len(a)
        print(MOIS, js, 'bid', None if b is None else len(b), 'ask', None if a is None else len(a), flush=True)
    if ajouts['bid'] and ajouts['ask']:
        ancien = pd.read_csv(O / f'BARS1_USATECH_{MOIS}.csv.gz', parse_dates=['ts'])
        bid = pd.concat(ajouts['bid']).drop_duplicates('ts').set_index('ts')
        ask = pd.concat(ajouts['ask']).drop_duplicates('ts').set_index('ts')
        J = bid.join(ask, lsuffix='_b', rsuffix='_a', how='inner').dropna()
        nouv = pd.DataFrame({'ts': J.index, 'o': (J.o_b + J.o_a) / 2, 'h': (J.h_b + J.h_a) / 2, 'l': (J.l_b + J.l_a) / 2,
                              'c': (J.c_b + J.c_a) / 2, 'vol': J.vol_b})
        tout = pd.concat([ancien, nouv]).drop_duplicates('ts').sort_values('ts')
        tout.to_csv(O / f'BARS1_USATECH_{MOIS}.csv.gz', index=False, compression='gzip')
        info['barres1'] = len(tout)
    info['jours_avec_donnees'] = int(sum(1 for x in info['inventaire'] if x['bid_records'] > 0))
    ip.write_text(json.dumps(info))
    restants = [x['jour'] for x in info['inventaire'] if x['bid_records'] == 0 and pd.Timestamp(x['jour']).weekday() < 5 and x['jour'] not in FERIES]
    print(MOIS, 'trous restants:', restants, flush=True)
print('REPARATION TERMINEE')
