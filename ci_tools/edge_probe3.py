#!/usr/bin/env python3
"""Probe bougies M1 natives Dukascopy: BID_candles_min_1.bi5 /
ASK_candles_min_1.bi5 par jour. Format suppose: records 24 octets
big-endian int32 temps(s), O, H, L, C (x diviseur), float volume."""
import json, lzma, pathlib, struct, time, urllib.request, urllib.error
import numpy as np
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE')
def fetch(sym, kind, y, mo, d):
    u = f'https://datafeed.dukascopy.com/datafeed/{sym}/{y}/{mo-1:02d}/{d:02d}/{kind}_candles_min_1.bi5'
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=30) as r: brut = r.read()
            dec = lzma.decompress(brut); n = len(dec) // 24
            arr = np.frombuffer(dec[:n*24], dtype='>u4').reshape(n, 6)
            return {'ok': True, 'records': int(n), 'taille_record': len(dec) // n if n else None,
                    'premier_temps_brut': int(arr[0, 0]), 'ohlc_brut_med': [float(np.median(arr[:, i])) for i in range(1, 5)]}
        except urllib.error.HTTPError as e: code = e.code; time.sleep(4)
        except Exception as e: code = type(e).__name__; time.sleep(4)
    return {'ok': False, 'err': code}
res = {}
for sym, div in (('EURUSD', 100000), ('XAUUSD', 1000), ('USA500IDXUSD', 1000)):
    res[sym] = {k: fetch(sym, k, 2021, 6, 15) for k in ('BID', 'ASK')}
    b = res[sym]['BID']
    if b.get('ok'): b['prix_median_divise'] = round(b['ohlc_brut_med'][3] / div, 5)
    print(sym, res[sym], flush=True)
(O / 'probe_bougies.json').write_text(json.dumps(res, indent=1))
print('PROBE BOUGIES TERMINE')
