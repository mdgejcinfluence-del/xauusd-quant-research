#!/usr/bin/env python3
"""USTECH-FADE collecte 1 mois: ticks USATECHIDXUSD .bi5 -> barres
5 min (mid OHLC + tick volume). 8 workers, retries anti-503,
idempotent. Inventaire jour par jour (aucun trou tolere ensuite)."""
import concurrent.futures, json, lzma, pathlib, sys, time, urllib.request
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/USTECH'); O.mkdir(parents=True, exist_ok=True)
MOIS = sys.argv[1]; DIV = 1000
SORTIE = O / f'BARS5_USATECH_{MOIS}.csv.gz'
if SORTIE.exists():
    print(MOIS, 'SKIP'); sys.exit(0)
def fetch(h):
    u = f'https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{h.year}/{h.month-1:02d}/{h.day:02d}/{h.hour:02d}h_ticks.bi5'
    for essai in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r: brut = r.read()
            if not brut: return None
            dec = lzma.decompress(brut); n = len(dec) // 20
            arr = np.frombuffer(dec[:n*20], dtype='>u4').reshape(n, 5)
            ts = pd.Timestamp(h) + pd.to_timedelta(arr[:, 0].astype(np.int64), unit='ms')
            return pd.DataFrame({'ts': ts, 'mid': (arr[:, 1] + arr[:, 2]) / (2 * DIV)})
        except Exception:
            time.sleep(3 * (essai + 1))
    return None
morceaux, inv = [], []
for jour in pd.date_range(f'{MOIS}-01', periods=31, freq='D'):
    if jour.strftime('%Y-%m') != MOIS: continue
    heures = [jour + pd.Timedelta(hours=hh) for hh in range(24)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: res = list(ex.map(fetch, heures))
    m = [d for d in res if d is not None and len(d)]
    if m: morceaux.append(pd.concat(m))
    inv.append({'jour': str(jour.date()), 'ticks': int(sum(len(x) for x in m)), 'heures_ok': len(m)})
D = pd.concat(morceaux).sort_values('ts')
g = D.set_index('ts').mid
B = pd.DataFrame({'o': g.resample('5min').first(), 'h': g.resample('5min').max(), 'l': g.resample('5min').min(),
                  'c': g.resample('5min').last(), 'vol': g.resample('5min').count()}).dropna().reset_index()
B.to_csv(SORTIE, index=False, compression='gzip')
info = {'mois': MOIS, 'ticks_total': int(sum(x['ticks'] for x in inv)), 'barres5': len(B),
        'jours_avec_donnees': int(sum(1 for x in inv if x['ticks'] > 0)), 'inventaire': inv}
(O / f'inventory_USATECH_{MOIS}.json').write_text(json.dumps(info))
print(MOIS, 'ticks', info['ticks_total'], 'barres5', len(B), 'jours', info['jours_avec_donnees'], flush=True)
