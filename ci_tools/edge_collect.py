#!/usr/bin/env python3
"""Collecte Dukascopy -> barres M1 bid/ask par paire-mois.
Usage: edge_collect.py PAIRE MOIS (ex EURUSD 2021-06).
Retries anti-503 (5 essais, backoff). Idempotent: SKIP si sortie presente.
Sortie: docs/checkpoints/PROGRAMME_EDGE/bars/BARS_{PAIRE}_{MOIS}.csv.gz
+ ligne d'inventaire inventory_{PAIRE}_{MOIS}.json."""
import concurrent.futures, json, lzma, pathlib, sys, time, urllib.request, urllib.error
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE'); (O / 'bars').mkdir(parents=True, exist_ok=True)
DIV = {'XAUUSD': 1000, 'EURUSD': 100000, 'GBPUSD': 100000, 'USDJPY': 1000, 'USA500IDXUSD': 1000}
PAIRE, MOIS = sys.argv[1], sys.argv[2]
SORTIE = O / 'bars' / f'BARS_{PAIRE}_{MOIS}.csv.gz'
if SORTIE.exists():
    print(PAIRE, MOIS, 'SKIP'); sys.exit(0)
def fetch(h):
    u = f'https://datafeed.dukascopy.com/datafeed/{PAIRE}/{h.year}/{h.month-1:02d}/{h.day:02d}/{h.hour:02d}h_ticks.bi5'
    for essai in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r: brut = r.read()
            if not brut: return None
            dec = lzma.decompress(brut); n = len(dec) // 20
            arr = np.frombuffer(dec[:n*20], dtype='>u4').reshape(n, 5)
            ts = pd.Timestamp(h) + pd.to_timedelta(arr[:, 0].astype(np.int64), unit='ms')
            return pd.DataFrame({'ts': ts, 'ask': arr[:, 1] / DIV[PAIRE], 'bid': arr[:, 2] / DIV[PAIRE]})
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
B = pd.DataFrame({
    'bid_o': D.set_index('ts').bid.resample('1min').first(), 'bid_h': D.set_index('ts').bid.resample('1min').max(),
    'bid_l': D.set_index('ts').bid.resample('1min').min(), 'bid_c': D.set_index('ts').bid.resample('1min').last(),
    'ask_o': D.set_index('ts').ask.resample('1min').first(), 'ask_h': D.set_index('ts').ask.resample('1min').max(),
    'ask_l': D.set_index('ts').ask.resample('1min').min(), 'ask_c': D.set_index('ts').ask.resample('1min').last(),
    'ticks': D.set_index('ts').bid.resample('1min').count()}).dropna().reset_index()
B.to_csv(SORTIE, index=False, compression='gzip')
info = {'paire': PAIRE, 'mois': MOIS, 'ticks_total': int(sum(x['ticks'] for x in inv)), 'barres_m1': len(B),
        'jours_avec_donnees': int(sum(1 for x in inv if x['ticks'] > 0)), 'inventaire_jours': inv}
(O / f'inventory_{PAIRE}_{MOIS}.json').write_text(json.dumps(info))
print(PAIRE, MOIS, 'ticks', info['ticks_total'], 'barres', len(B), 'jours', info['jours_avec_donnees'], flush=True)
