#!/usr/bin/env python3
"""USTECH collecte v2 (deviation declaree): bougies 1 min natives
Dukascopy BID/ASK_candles_min_1.bi5 (records 24 octets: sec, O,H,L,C
x1000, volume flottant = tick volume). Prix mid, volume somme.
-> BARS1_USATECH_{MOIS}.csv.gz (barres 1 min). Idempotent."""
import concurrent.futures, json, lzma, pathlib, struct, sys, time, urllib.request
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/USTECH'); O.mkdir(parents=True, exist_ok=True)
MOIS = sys.argv[1] if len(sys.argv) > 1 else None
SORTIE = O / f'BARS1_USATECH_{MOIS}.csv.gz' if MOIS else None
if SORTIE is not None and SORTIE.exists():
    print(MOIS, 'SKIP'); sys.exit(0)
def fetch_jour(kind, jour):
    u = f'https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{jour.year}/{jour.month-1:02d}/{jour.day:02d}/{kind}_candles_min_1.bi5'
    for essai in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r: brut = r.read()
            dec = lzma.decompress(brut); n = len(dec) // 24
            arr = np.frombuffer(dec[:n*24], dtype='>u4').reshape(n, 6)
            vol = arr[:, 5].copy().view('>f4').astype(float) if False else np.frombuffer(dec[:n*24], dtype='>f4').reshape(n, 6)[:, 5]
            ts = pd.Timestamp(jour) + pd.to_timedelta(arr[:, 0].astype(np.int64), unit='s')
            return pd.DataFrame({'ts': ts, 'o': arr[:, 1] / 1000, 'h': arr[:, 2] / 1000, 'l': arr[:, 3] / 1000,
                                 'c': arr[:, 4] / 1000, 'vol': vol})
        except Exception:
            time.sleep(4 * (essai + 1))
    return None
if __name__ == '__main__':
    def journee(jour):
        return jour, fetch_jour('BID', jour), fetch_jour('ASK', jour)
    jours = [j for j in pd.date_range(f'{MOIS}-01', periods=31, freq='D') if j.strftime('%Y-%m') == MOIS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: resultats = list(ex.map(journee, jours))
    frames = {'bid': [], 'ask': []}; inv = []
    for jour, b, a in resultats:
        if b is not None: frames['bid'].append(b)
        if a is not None: frames['ask'].append(a)
        inv.append({'jour': str(jour.date()), 'bid_records': 0 if b is None else len(b), 'ask_records': 0 if a is None else len(a)})
    bid = pd.concat(frames['bid']).drop_duplicates('ts').set_index('ts').sort_index()
    ask = pd.concat(frames['ask']).drop_duplicates('ts').set_index('ts').sort_index()
    J = bid.join(ask, lsuffix='_b', rsuffix='_a', how='inner').dropna()
    B = pd.DataFrame({'ts': J.index, 'o': (J.o_b + J.o_a) / 2, 'h': (J.h_b + J.h_a) / 2, 'l': (J.l_b + J.l_a) / 2,
                      'c': (J.c_b + J.c_a) / 2, 'vol': J.vol_b})
    B.to_csv(SORTIE, index=False, compression='gzip')
    info = {'mois': MOIS, 'barres1': len(B), 'jours_avec_donnees': int(sum(1 for x in inv if x['bid_records'] > 0)), 'inventaire': inv}
    (O / f'inventory_USATECH_{MOIS}.json').write_text(json.dumps(info))
    print(MOIS, 'barres1', len(B), 'jours', info['jours_avec_donnees'], flush=True)
