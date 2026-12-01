#!/usr/bin/env python3
"""MA-062 Axe D: collecte Dukascopy USDJPY et XAGUSD (meme
connecteur public gratuit que le corpus XAU du projet; flux de
cotations d'un fournisseur tiers — jamais presente comme HFM).
Fenetre: jours du corpus XAU (2026-09-24 -> 11-30), heures
04-21 UTC. Sortie: barres M1 (mid) par instrument dans /tmp."""
import io, lzma, pathlib, struct, sys, urllib.request
import numpy as np, pandas as pd
TMP = pathlib.Path('/tmp/ma062'); TMP.mkdir(exist_ok=True)
def telecharger(instrument, h):
    u = f'https://datafeed.dukascopy.com/datafeed/{instrument}/{h.year}/{h.month-1:02d}/{h.day:02d}/{h.hour:02d}h_ticks.bi5'
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=30) as r: brut = r.read()
    except Exception: return None
    if not brut: return None
    try: dec = lzma.decompress(brut)
    except Exception: return None
    n = len(dec) // 20; arr = np.frombuffer(dec[:n*20], dtype='>u4').reshape(n, 5)
    base = np.datetime64(h.tz_localize(None), 'ms')
    return pd.DataFrame({'ts': base + arr[:, 0].astype(np.int64).astype('timedelta64[ms]'),
                         'bid': arr[:, 2].astype(float) / 1000, 'ask': arr[:, 1].astype(float) / 1000})
def main():
    jours = pd.date_range('2026-09-24', '2026-11-30', freq='D')
    for instrument in ('USDJPY', 'XAGUSD'):
        morceaux = []
        for j in jours:
            if j.dayofweek >= 5: continue
            for hh in range(4, 22):
                d = telecharger(instrument, j + pd.Timedelta(hours=hh))
                if d is not None and len(d): morceaux.append(d)
        T = pd.concat(morceaux).sort_values('ts')
        T['mid'] = (T.bid + T.ask) / 2
        M1 = T.set_index('ts').mid.resample('1min').last().ffill().dropna()
        M1.to_frame('mid').to_parquet(TMP / f'{instrument}_m1.parquet')
        print(instrument, 'ticks:', len(T), '| minutes:', len(M1), '|', M1.index.min(), '->', M1.index.max())
if __name__ == '__main__': main()
