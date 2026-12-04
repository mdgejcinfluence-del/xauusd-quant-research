#!/usr/bin/env python3
"""PROPFIRM-114 collecte D1: bougies 1min natives Dukascopy ->
barres journalieres ET (mid OHLC + low + volume + stats RTH).
Usage: prop_collect.py INSTR ANNEE. Idempotent, 8 workers."""
import concurrent.futures, json, lzma, pathlib, sys, time, urllib.request
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/D1'); O.mkdir(parents=True, exist_ok=True)
INSTR, ANNEE = sys.argv[1], int(sys.argv[2]); DIV = 1000
SORTIE = O / f'D1_{INSTR}_{ANNEE}.csv'
if SORTIE.exists():
    print(INSTR, ANNEE, 'SKIP'); sys.exit(0)
def fetch_jour(kind, jour):
    u = f'https://datafeed.dukascopy.com/datafeed/{INSTR}/{jour.year}/{jour.month-1:02d}/{jour.day:02d}/{kind}_candles_min_1.bi5'
    for essai in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r: brut = r.read()
            dec = lzma.decompress(brut); n = len(dec) // 24
            if n == 0: return None
            arr = np.frombuffer(dec[:n*24], dtype='>u4').reshape(n, 6)
            vol = np.frombuffer(dec[:n*24], dtype='>f4').reshape(n, 6)[:, 5]
            ts = pd.Timestamp(jour) + pd.to_timedelta(arr[:, 0].astype(np.int64), unit='s')
            return pd.DataFrame({'ts': ts, 'o': arr[:, 1] / DIV, 'h': arr[:, 2] / DIV, 'l': arr[:, 3] / DIV, 'c': arr[:, 4] / DIV, 'vol': vol})
        except Exception:
            time.sleep(4 * (essai + 1))
    return None
def journee(jour):
    return jour, fetch_jour('BID', jour), fetch_jour('ASK', jour)
jours = pd.date_range(f'{ANNEE}-01-01', f'{ANNEE}-12-31', freq='D')
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: res = list(ex.map(journee, jours))
frames = {'bid': [], 'ask': []}; inv_mois = {}
for jour, b, a in res:
    cle = jour.strftime('%Y-%m')
    inv_mois.setdefault(cle, 0)
    if b is not None and len(b): frames['bid'].append(b); inv_mois[cle] += 1
    if a is not None and len(a): frames['ask'].append(a)
if frames['bid'] and frames['ask']:
    bid = pd.concat(frames['bid']).drop_duplicates('ts').set_index('ts').sort_index()
    ask = pd.concat(frames['ask']).drop_duplicates('ts').set_index('ts').sort_index()
    J = bid.join(ask, lsuffix='_b', rsuffix='_a', how='inner').dropna()
    M = pd.DataFrame({'ts': J.index, 'o': (J.o_b + J.o_a) / 2, 'h': (J.h_b + J.h_a) / 2, 'l': (J.l_b + J.l_a) / 2,
                      'c': (J.c_b + J.c_a) / 2, 'vol': J.vol_b})
    M['et'] = M.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    M['date_et'] = M.et.dt.date.astype(str); M['min_et'] = M.et.dt.hour * 60 + M.et.dt.minute
    lignes = []
    for d, g in M.groupby('date_et'):
        rth = g[(g.min_et >= 570) & (g.min_et < 960)]
        lignes.append({'date_et': d, 'o': g.o.iloc[0], 'h': g.h.max(), 'l': g.l.min(), 'c': g.c.iloc[-1], 'vol': g.vol.sum(),
                       'vol_rth': rth.vol.sum() if len(rth) else 0.0,
                       'amp_rth': (rth.h.max() - rth.l.min()) if len(rth) else 0.0})
    D1 = pd.DataFrame(lignes)
else:
    D1 = pd.DataFrame(columns=['date_et', 'o', 'h', 'l', 'c', 'vol', 'vol_rth', 'amp_rth'])
D1.to_csv(SORTIE, index=False)
info = {'instrument': INSTR, 'annee': ANNEE, 'jours_donnees': int(len(D1)), 'jours_avec_records_par_mois': inv_mois}
(O / f'inventory_D1_{INSTR}_{ANNEE}.json').write_text(json.dumps(info))
print(INSTR, ANNEE, 'jours D1:', len(D1), flush=True)
