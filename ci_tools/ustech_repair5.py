#!/usr/bin/env python3
"""Derniere tentative ciblee: 5 jours persistant apres reparation."""
import json, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ustech_collect import fetch_jour, O
CIBLES = [('2022-03','2022-03-18'), ('2022-11','2022-11-21'), ('2023-07','2023-07-05'), ('2023-10','2023-10-26'), ('2025-02','2025-02-07')]
for MOIS, js in CIBLES:
    ip = O / f'inventory_USATECH_{MOIS}.json'; info = json.load(open(ip))
    jour = pd.Timestamp(js); b, a = fetch_jour('BID', jour), fetch_jour('ASK', jour)
    print(MOIS, js, 'bid', None if b is None else len(b), 'ask', None if a is None else len(a), flush=True)
    for x in info['inventaire']:
        if x['jour'] == js:
            x['bid_records'] = 0 if b is None else len(b); x['ask_records'] = 0 if a is None else len(a)
    if b is not None and a is not None and len(b) and len(a):
        ancien = pd.read_csv(O / f'BARS1_USATECH_{MOIS}.csv.gz', parse_dates=['ts'])
        bid = b.drop_duplicates('ts').set_index('ts'); ask = a.drop_duplicates('ts').set_index('ts')
        J = bid.join(ask, lsuffix='_b', rsuffix='_a', how='inner').dropna()
        nouv = pd.DataFrame({'ts': J.index, 'o': (J.o_b + J.o_a) / 2, 'h': (J.h_b + J.h_a) / 2, 'l': (J.l_b + J.l_a) / 2,
                              'c': (J.c_b + J.c_a) / 2, 'vol': J.vol_b})
        tout = pd.concat([ancien, nouv]).drop_duplicates('ts').sort_values('ts')
        tout.to_csv(O / f'BARS1_USATECH_{MOIS}.csv.gz', index=False, compression='gzip')
        info['barres1'] = len(tout)
    info['jours_avec_donnees'] = int(sum(1 for x in info['inventaire'] if x['bid_records'] > 0))
    ip.write_text(json.dumps(info))
print('TENTE')
