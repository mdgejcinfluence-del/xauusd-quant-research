#!/usr/bin/env python3
"""Collecte bougies M1 natives Dukascopy (BID/ASK_candles_min_1.bi5,
records 24 octets: sec depuis minuit, O,H,L,C x diviseur, volume).
Usage: edge_collect.py PAIRE ANNEE -> tous les mois de l'annee
(2026: janvier-aout seulement). Idempotent par mois."""
import json, lzma, pathlib, sys, time, urllib.request, urllib.error
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE'); (O / 'bars').mkdir(parents=True, exist_ok=True)
DIV = {'XAUUSD': 1000, 'EURUSD': 100000, 'GBPUSD': 100000, 'USDJPY': 1000, 'USA500IDXUSD': 1000}
PAIRE, ANNEE = sys.argv[1], int(sys.argv[2])
def fetch_jour(kind, jour):
    u = f'https://datafeed.dukascopy.com/datafeed/{PAIRE}/{jour.year}/{jour.month-1:02d}/{jour.day:02d}/{kind}_candles_min_1.bi5'
    for essai in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r: brut = r.read()
            dec = lzma.decompress(brut); n = len(dec) // 24
            arr = np.frombuffer(dec[:n*24], dtype='>u4').reshape(n, 6)
            ts = pd.Timestamp(jour) + pd.to_timedelta(arr[:, 0].astype(np.int64), unit='s')
            return pd.DataFrame({'ts': ts, 'o': arr[:, 1] / DIV[PAIRE], 'h': arr[:, 2] / DIV[PAIRE],
                                 'l': arr[:, 3] / DIV[PAIRE], 'c': arr[:, 4] / DIV[PAIRE]})
        except Exception:
            time.sleep(4 * (essai + 1))
    return None
mois_liste = range(1, 13) if ANNEE < 2026 else range(1, 9)
for m in mois_liste:
    MOIS = f'{ANNEE}-{m:02d}'; SORTIE = O / 'bars' / f'BARS_{PAIRE}_{MOIS}.csv.gz'
    if SORTIE.exists():
        print(PAIRE, MOIS, 'SKIP', flush=True); continue
    import concurrent.futures
    def journee(jour):
        return jour, fetch_jour('BID', jour), fetch_jour('ASK', jour)
    jours = [j for j in pd.date_range(f'{MOIS}-01', periods=31, freq='D') if j.strftime('%Y-%m') == MOIS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: resultats = list(ex.map(journee, jours))
    frames = {'bid': [], 'ask': []}; inv = []
    for jour, b, a in resultats:
        if b is not None: frames['bid'].append(b)
        if a is not None: frames['ask'].append(a)
        inv.append({'jour': str(jour.date()), 'bid_records': 0 if b is None else len(b), 'ask_records': 0 if a is None else len(a)})
    B = None
    if frames['bid'] and frames['ask']:
        bid = pd.concat(frames['bid']).drop_duplicates('ts').set_index('ts').sort_index()
        ask = pd.concat(frames['ask']).drop_duplicates('ts').set_index('ts').sort_index()
        B = bid.join(ask, lsuffix='_bid', rsuffix='_ask', how='inner').dropna().reset_index()
        B.columns = ['ts', 'bid_o', 'bid_h', 'bid_l', 'bid_c', 'ask_o', 'ask_h', 'ask_l', 'ask_c']
        B.to_csv(SORTIE, index=False, compression='gzip')
    info = {'paire': PAIRE, 'mois': MOIS, 'barres_m1': 0 if B is None else len(B),
            'jours_avec_donnees': int(sum(1 for x in inv if x['bid_records'] > 0)), 'inventaire_jours': inv}
    (O / f'inventory_{PAIRE}_{MOIS}.json').write_text(json.dumps(info))
    print(PAIRE, MOIS, 'barres', info['barres_m1'], 'jours', info['jours_avec_donnees'], flush=True)
