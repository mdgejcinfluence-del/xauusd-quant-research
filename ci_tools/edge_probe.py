#!/usr/bin/env python3
"""Probe v2: retries + delai + code HTTP (v1 throttlee, 503)."""
import json, lzma, pathlib, time, urllib.request, urllib.error
import numpy as np
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE'); O.mkdir(parents=True, exist_ok=True)
PLAGES = {'XAUUSD': (1000, 7000), 'EURUSD': (0.5, 2.0), 'GBPUSD': (0.8, 2.5), 'USDJPY': (50, 300),
          'USA100IDXUSD': (3000, 50000), 'USA500IDXUSD': (800, 12000)}
def fetch(sym, y, mo, d, h):
    u = f'https://datafeed.dukascopy.com/datafeed/{sym}/{y}/{mo-1:02d}/{d:02d}/{h:02d}h_ticks.bi5'
    for essai in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=30) as r: brut = r.read()
            dec = lzma.decompress(brut); n = len(dec) // 20
            arr = np.frombuffer(dec[:n*20], dtype='>u4').reshape(n, 5); raw = arr[:, 1].astype(float)
            lo, hi = PLAGES[sym]
            for div in (100000, 1000, 100):
                med = float(np.median(raw)) / div
                if lo <= med <= hi: return {'ok': True, 'ticks': int(n), 'diviseur': div, 'prix_median': round(med, 5)}
            return {'ok': True, 'ticks': int(n), 'diviseur': None, 'brut_median': float(np.median(raw))}
        except urllib.error.HTTPError as e:
            code = e.code; time.sleep(5)
        except Exception as e:
            code = type(e).__name__; time.sleep(5)
    return {'ok': False, 'err': code}
res = {}
for sym in PLAGES:
    res[sym] = {'2021-06-15_10h': fetch(sym, 2021, 6, 15, 10), '2019-06-17_10h': fetch(sym, 2019, 6, 17, 10),
                '2026-08-17_10h': fetch(sym, 2026, 8, 17, 10)}
    print(sym, res[sym], flush=True); time.sleep(2)
(O / 'probe_instruments.json').write_text(json.dumps(res, indent=1))
print('PROBE TERMINE')
