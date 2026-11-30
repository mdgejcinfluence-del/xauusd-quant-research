#!/usr/bin/env python3
"""MA-048: normalisation streaming du CSV tick MT5 -> Parquet.
REGLE CRITIQUE: Bid et Ask sont parsés nullable, tries par timestamp,
forward-fill SEPAREMENT, et seulement ensuite spread/mid sont calcules.
Le fichier (~950 Mo) n'est jamais charge entierement en memoire:
lecture par chunks, ecriture Parquet incrementale."""
import pathlib
import numpy as np, pandas as pd

SRC = pathlib.Path('data/derived/MA_048/XAUUSD_202609241000_202611301103.csv')
OUT = pathlib.Path('data/derived/MA_048/hfm_ticks_normalized.parquet')

def normaliser(src=SRC, out=OUT, chunksize=2_000_000):
    import pyarrow as pa, pyarrow.parquet as pq
    out.parent.mkdir(parents=True, exist_ok=True)
    lecteur = pd.read_csv(src, sep=None, engine='python', chunksize=chunksize)
    writer = None; dernier_bid = dernier_ask = np.nan; total = 0
    for chunk in lecteur:
        cols = {c.lower().strip(): c for c in chunk.columns}
        tcol = cols.get('time') or cols.get('<time>') or chunk.columns[0]
        bcol = cols.get('bid') or cols.get('<bid>'); acol = cols.get('ask') or cols.get('<ask>')
        lcol = cols.get('last') or cols.get('<last>'); vcol = cols.get('volume') or cols.get('<volume>')
        fcol = cols.get('flags') or cols.get('<flags>')
        d = pd.DataFrame({'ts': pd.to_datetime(chunk[tcol], format='%Y.%m.%d %H:%M:%S.%f'),
                          'bid_raw': pd.to_numeric(chunk[bcol], errors='coerce') if bcol else np.nan,
                          'ask_raw': pd.to_numeric(chunk[acol], errors='coerce') if acol else np.nan,
                          'last_raw': pd.to_numeric(chunk[lcol], errors='coerce') if lcol else np.nan,
                          'volume_raw': pd.to_numeric(chunk[vcol], errors='coerce') if vcol else np.nan,
                          'flags': pd.to_numeric(chunk[fcol], errors='coerce') if fcol else np.nan})
        d = d.sort_values('ts', kind='stable')
        # forward-fill separe, en chainant le dernier etat du chunk precedent
        d['bid'] = d.bid_raw.ffill(); d['ask'] = d.ask_raw.ffill()
        if not np.isnan(dernier_bid): d.loc[d.bid.isna(), 'bid'] = dernier_bid
        if not np.isnan(dernier_ask): d.loc[d.ask.isna(), 'ask'] = dernier_ask
        d['bid'] = d.bid.ffill(); d['ask'] = d.ask.ffill()
        dernier_bid = d.bid.iloc[-1] if len(d) else dernier_bid
        dernier_ask = d.ask.iloc[-1] if len(d) else dernier_ask
        # spread/mid SEULEMENT apres ffill (jamais avant)
        d['spread'] = d.ask - d.bid; d['mid'] = (d.bid + d.ask) / 2
        table = pa.Table.from_pandas(d, preserve_index=False)
        if writer is None: writer = pq.ParquetWriter(out, table.schema)
        writer.write_table(table); total += len(d)
    if writer: writer.close()
    print('ticks normalises:', total, '->', out)

if __name__ == '__main__': normaliser()
