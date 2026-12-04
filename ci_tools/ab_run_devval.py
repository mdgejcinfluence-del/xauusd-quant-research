#!/usr/bin/env python3
"""AB-118 dev+validation seulement (test verrouille)."""
import json, sys
sys.path.insert(0, 'ci_tools')
import pandas as pd
from ab_moteur import charger, prep_B, trades_B, appliquer_plafond, metriques_B, O
DATA = {k: prep_B(D) for k, D in charger().items()}
dates_ref = DATA['USTECH'].date_et
b1 = dates_ref.iloc[int(len(dates_ref) * 0.50)]; b2 = dates_ref.iloc[int(len(dates_ref) * 0.75)]
print('bornes: dev <', b1, ' val <', b2, ' test apres')
par = {k: trades_B(D) for k, D in DATA.items()}
T = pd.DataFrame(appliquer_plafond(par))
T['segment'] = ['dev' if t < b1 else ('val' if t < b2 else 'test') for t in T.t_entree]
T['annee'] = T.t_entree.str[:4].astype(int)
T.to_csv(O / 'ab_trades_B.csv', index=False)
print('trades B total (comptage):', len(T), dict(T.groupby('indice').size()))
res = {}
for seg in ('dev', 'val'):
    S = T[T.segment == seg]
    res[seg] = {'tous': metriques_B(S), 'par_indice': {k: metriques_B(g) for k, g in S.groupby('indice')}}
    print(seg, 'TOUS:', res[seg]['tous'], flush=True)
    for k, m in res[seg]['par_indice'].items(): print('  ', k, m, flush=True)
(O / 'ab_devval.json').write_text(json.dumps(res, indent=1, default=str))
print('DEVVAL TERMINE (test non lu)')
