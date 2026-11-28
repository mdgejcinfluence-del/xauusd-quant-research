#!/usr/bin/env python3
"""MISSION 013 (local, gele seq556): (1) identification du fuseau par
appariement prix releve <-> ticks Dukascopy UTC (fenetre 20-27 nov 2026);
(2) si alignement etabli, conditions d'entree des episodes alignes contre
temoin (memes jours/heures sans entree). Aucun fuseau choisi sur la
performance: critere = erreur de prix minimale et stable."""
import csv, glob, json, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRADER_003_013'); OUT.mkdir(parents=True, exist_ok=True)
fmt = '%Y.%m.%d %H:%M:%S'
import datetime as dt

def main():
    trades = list(csv.DictReader(open('docs/checkpoints/TRADER_003/trades_certified.csv')))
    for t in trades:
        t['o'] = dt.datetime.strptime(t['open_time'], fmt); t['c'] = dt.datetime.strptime(t['close_time'], fmt)
        for k in ('size', 'open_price', 'close_price', 'profit'): t[k] = float(t[k])
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-11-2*.parquet')):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts'); mid = ((df.bid + df.ask) / 2).resample('1s').last().ffill(limit=300).dropna()
    events = []
    for t in trades:
        if dt.date(2026, 11, 20) <= t['o'].date() <= dt.date(2026, 11, 27):
            events.append((pd.Timestamp(t['o']), t['open_price'], 'open'))
            events.append((pd.Timestamp(t['c']), t['close_price'], 'close'))
    mid = mid[~mid.index.duplicated(keep='first')].sort_index()
    vals = mid.values; idx = mid.index
    def prix_a(t2):
        i = idx.get_indexer([t2], method='nearest')[0]
        if abs((idx[i] - t2).total_seconds()) > 180: return None
        return float(vals[i])
    results = {}
    for off_h in np.arange(-12, 12.01, 0.5):
        errs = []
        for ts, px, _ in events:
            v = prix_a(ts + pd.Timedelta(hours=float(off_h)))
            if v is not None: errs.append(abs(v - px) / px * 10000)
        if len(errs) >= 20: results[float(off_h)] = {'n': len(errs), 'erreur_mediane_bp': float(np.median(errs)), 'erreur_p90_bp': float(np.percentile(errs, 90))}
    best = min(results, key=lambda k: results[k]['erreur_mediane_bp'])
    ranked = sorted(results.items(), key=lambda kv: kv[1]['erreur_mediane_bp'])[:6]
    out = {'evenements_apparies': len(events), 'meilleurs_decalages': {str(k): v for k, v in ranked},
           'decalage_retenu_h': best, 'critere': 'erreur mediane minimale, a confirmer par stabilite ouvertures/clotures'}
    # stabilite: ouvertures seules et clotures seules au meilleur decalage
    for kind in ('open', 'close'):
        errs = []
        for ts, px, k in events:
            if k != kind: continue
            v = prix_a(ts + pd.Timedelta(hours=best))
            if v is not None: errs.append(abs(v - px) / px * 10000)
        out[f'erreur_{kind}_au_mieux_bp'] = float(np.median(errs)) if errs else None
    (OUT / 'TIMEZONE_AND_TRIGGER.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
