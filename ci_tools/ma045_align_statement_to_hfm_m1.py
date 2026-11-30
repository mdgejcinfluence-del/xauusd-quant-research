#!/usr/bin/env python3
"""MA-045: alignement statement HFM <-> bougies M1. Critere prix seul:
part des prix d'ouverture/cloture dans [Low-0,20; High+0,20] de la
bougie correspondante, pour chaque decalage discret -3h..+3h."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_045')
bars = pd.read_parquet(O / 'hfm_m1_bars.parquet').set_index('time')
T = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time', 'close_time'])
res = {}
for decal in range(-3, 4):
    dedans_o = dedans_c = tot = 0
    for _, r in T.iterrows():
        for instant, prix, cle in [(r.open_time, r.open_price, 'o'), (r.close_time, r.close_price, 'c')]:
            t = (instant - pd.Timedelta(hours=decal)).floor('min')
            if t in bars.index:
                b = bars.loc[t]; tot += 1
                if b.low - 0.20 <= prix <= b.high + 0.20:
                    if cle == 'o': dedans_o += 1
                    else: dedans_c += 1
    res[f'{decal:+d}h'] = {'prix_testes': tot, 'ouvertures_dedans': dedans_o, 'clotures_dedans': dedans_c,
                          'taux': round((dedans_o + dedans_c) / max(tot, 1) * 100, 1)}
best = max(res, key=lambda k: res[k]['taux'])
(O / 'ALIGNMENT.json').write_text(json.dumps({'par_decalage': res, 'meilleur': best}, indent=1))
print(res); print('meilleur decalage:', best)
