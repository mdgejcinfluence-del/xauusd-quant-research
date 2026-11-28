#!/usr/bin/env python3
"""MA-019 (gele seq570): prix executes du releve contre cotes executables
Dukascopy aux instants alignes (octobre UTC+3, novembre UTC+2)."""
import csv, glob, json, pathlib, datetime as dt
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRADER_003_019'); OUT.mkdir(parents=True, exist_ok=True)
fmt = '%Y.%m.%d %H:%M:%S'

def charge(pattern):
    dfs = []
    for f in sorted(glob.glob(pattern)):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    return df.set_index('ts')

def main():
    trades = list(csv.DictReader(open('docs/checkpoints/TRADER_003/trades_certified.csv')))
    fenetres = [('octobre', charge('research/MA-EDGE-02/data/duka_2026-10-*.parquet'), 3.0, dt.date(2026, 10, 6), dt.date(2026, 10, 8)),
                ('novembre', charge('research/MA-EDGE-02/data/duka_2026-11-2*.parquet'), 2.0, dt.date(2026, 11, 20), dt.date(2026, 11, 27))]
    rows = []
    for nom, df, off, d0, d1 in fenetres:
        idx = df.index; bids = df.bid.values; asks = df.ask.values
        def cote(ts_utc):
            i = idx.get_indexer([ts_utc], method='nearest')[0]
            if abs((idx[i] - ts_utc).total_seconds()) > 5: return None
            return float(bids[i]), float(asks[i])
        for t in trades:
            o = dt.datetime.strptime(t['open_time'], fmt); c = dt.datetime.strptime(t['close_time'], fmt)
            for quand, ts, px, typ in (('ouverture', o, float(t['open_price']), t['type']), ('cloture', c, float(t['close_price']), t['type'])):
                if not (d0 <= ts.date() <= d1): continue
                cc = cote(pd.Timestamp(ts - dt.timedelta(hours=off)))
                if cc is None: continue
                bid, ask = cc
                ref = ask if (typ == 'buy') == (quand == 'ouverture') else bid
                rows.append({'fenetre': nom, 'evenement': quand, 'type': typ,
                             'ecart_execution_vs_cote_bp': (px - ref) / ref * 10000, 'spread_duka_bp': (ask - bid) / ((ask + bid) / 2) * 10000})
    df_r = pd.DataFrame(rows)
    df_r.to_csv(OUT / 'EXECUTION_PRICE_RECONCILIATION.csv', index=False)
    df_r.to_csv(OUT / 'BROKER_VS_DUKASCOPY_COMPARISON.csv', index=False)
    res = {}
    for (f, e), g in df_r.groupby(['fenetre', 'evenement']):
        res[f'{f}/{e}'] = {'n': len(g), 'ecart_median_bp': float(g.ecart_execution_vs_cote_bp.median()),
                           'ecart_p90_abs_bp': float(g.ecart_execution_vs_cote_bp.abs().quantile(.9)),
                           'spread_duka_median_bp': float(g.spread_duka_bp.median())}
    (OUT / 'EXECUTION_RECON_SUMMARY.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
