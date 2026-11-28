#!/usr/bin/env python3
"""MA-018: verification independante de l'alignement UTC+2 sur la fenetre
d'octobre, par appariement de prix (meme methode que seq557, aucun
critere de performance). Le decalage -2h doit etre le minimum net."""
import csv, glob, json, pathlib, datetime as dt
import numpy as np, pandas as pd

fmt = '%Y.%m.%d %H:%M:%S'

def main():
    trades = list(csv.DictReader(open('docs/checkpoints/TRADER_003/trades_certified.csv')))
    events = []
    for t in trades:
        o = dt.datetime.strptime(t['open_time'], fmt); c = dt.datetime.strptime(t['close_time'], fmt)
        if dt.date(2026, 10, 6) <= o.date() <= dt.date(2026, 10, 8):
            events.append((pd.Timestamp(o), float(t['open_price']))); events.append((pd.Timestamp(c), float(t['close_price'])))
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-10-*.parquet')):
        dfs.append(pd.read_parquet(f))
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts'); mid = ((df.bid + df.ask) / 2).resample('1s').last().ffill(limit=300).dropna()
    mid = mid[~mid.index.duplicated(keep='first')].sort_index()
    vals, idx = mid.values, mid.index
    def prix_a(t2):
        i = idx.get_indexer([t2], method='nearest')[0]
        return float(vals[i]) if abs((idx[i] - t2).total_seconds()) <= 180 else None
    res = {}
    for off in np.arange(-12, 12.01, 0.5):
        errs = [abs(v - px) / px * 10000 for ts, px in events if (v := prix_a(ts + pd.Timedelta(hours=float(off)))) is not None]
        if len(errs) >= 20: res[float(off)] = {'n': len(errs), 'erreur_mediane_bp': float(np.median(errs))}
    ranked = sorted(res.items(), key=lambda kv: kv[1]['erreur_mediane_bp'])[:5]
    out = {'evenements': len(events), 'meilleurs_decalages': {str(k): v for k, v in ranked},
           'decalage_attendu_-2h_bp': res.get(-2.0), 'alignement_confirme': bool(ranked and ranked[0][0] == -2.0)}
    dest = pathlib.Path('docs/checkpoints/TRADER_003_018'); dest.mkdir(parents=True, exist_ok=True)
    (dest / 'ALIGNMENT_VERIFICATION_OCTOBER.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
