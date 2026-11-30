#!/usr/bin/env python3
"""MA-045: validation du fichier HFM M1 XAUUSDc1.csv."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_045'); O.mkdir(parents=True, exist_ok=True)
df = pd.read_csv('/tmp/arena-coding-uploads/XAUUSDc1.csv', header=None,
                 names=['date', 'heure', 'open', 'high', 'low', 'close', 'tick_volume'])
df['time'] = pd.to_datetime(df.date + ' ' + df.heure)
res = {'lignes': int(len(df)), 'debut': str(df.time.min()), 'fin': str(df.time.max()),
       'doublons_timestamp': int(df.time.duplicated().sum()),
       'ordre_strictement_croissant': bool(df.time.is_monotonic_increasing),
       'ohlc_invalides': int(((df.high < df[['open', 'close']].max(axis=1)) | (df.low > df[['open', 'close']].min(axis=1))).sum()),
       'volumes_negatifs': int((df.tick_volume < 0).sum()),
       'minutes_manquantes_hors_weekend': int(((df.time.diff().dt.total_seconds() > 3600)).sum())}
df.to_parquet(O / 'hfm_m1_bars.parquet')
(O / 'HFM_M1_VALIDATION.json').write_text(json.dumps(res, indent=1))
print(res)
