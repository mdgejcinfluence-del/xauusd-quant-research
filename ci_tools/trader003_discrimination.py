#!/usr/bin/env python3
"""MA-017 (gele seq565): variables discriminantes entrees vs non-entrees.
Registres CSV + statistiques de discrimination. Fenetre tick, UTC+2."""
import csv, glob, json, pathlib, datetime as dt
import numpy as np, pandas as pd

import sys
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'docs/checkpoints/TRADER_003_017'); OUT.mkdir(parents=True, exist_ok=True)
GLOB_TICKS = sys.argv[1] if len(sys.argv) > 1 else 'research/MA-EDGE-02/data/duka_2026-11-2*.parquet'
TZ_H = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0  # defaut 2.0 = protocole MA-017 (novembre); octobre = 3.0 (seq568, heure d ete)
fmt = '%Y.%m.%d %H:%M:%S'

def main():
    trades = list(csv.DictReader(open('docs/checkpoints/TRADER_003/trades_certified.csv')))
    for t in trades:
        t['o'] = dt.datetime.strptime(t['open_time'], fmt); t['c'] = dt.datetime.strptime(t['close_time'], fmt)
        for k in ('size', 'open_price', 'close_price', 'profit'): t[k] = float(t[k])
    trades.sort(key=lambda t: t['o'])
    eps, cur, end = [], [], None
    for t in trades:
        if cur and t['o'] > end: eps.append(cur); cur, end = [], None
        cur.append(t); end = max(end or t['c'], t['c'])
    if cur: eps.append(cur)
    interv = [(min(t['o'] for t in g) - dt.timedelta(hours=TZ_H), max(t['c'] for t in g) - dt.timedelta(hours=TZ_H)) for g in eps]
    starts = {pd.Timestamp(min(t['o'] for t in g) - dt.timedelta(hours=TZ_H)).floor('min'): g[0]['type'] for g in eps}
    dfs = []
    for f in sorted(glob.glob(GLOB_TICKS)):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts')
    mid = (df.bid + df.ask) / 2
    b = mid.resample('1min').last().dropna()
    spr = ((df.ask - df.bid) / mid * 10000).resample('1min').median().reindex(b.index)
    px = b
    ret = {h: (px / px.shift(h) - 1) * 10000 for h in (3, 15, 30, 60)}
    logr = np.log(px / px.shift(1)) * 10000
    sma20, sma60 = px.rolling(20).mean(), px.rolling(60).mean()
    sd20 = px.rolling(20).std()
    delta = px.diff(); gain = delta.clip(lower=0).rolling(14).mean(); loss = (-delta.clip(upper=0)).rolling(14).mean()
    rsi = 100 - 100 / (1 + gain / loss.replace(0, np.nan))
    hi60, lo60 = px.rolling(60).max(), px.rolling(60).min()
    vol15, vol60 = logr.rolling(15).std(), logr.rolling(60).std()
    def row(i, d):
        return {'ret15_signe': float(d * ret[15].iloc[i]), 'ret30_signe': float(d * ret[30].iloc[i]), 'ret3_signe': float(d * ret[3].iloc[i]),
                'dist_sma20_bp': float(d * (px.iloc[i] / sma20.iloc[i] - 1) * 10000), 'dist_sma60_bp': float(d * (px.iloc[i] / sma60.iloc[i] - 1) * 10000),
                'rsi_extremite': float((50 - rsi.iloc[i]) if d > 0 else (rsi.iloc[i] - 50)),
                'dist_bande_bp': float(((px.iloc[i] - (sma20.iloc[i] - 2 * sd20.iloc[i])) / px.iloc[i] * 10000) if d > 0 else (((sma20.iloc[i] + 2 * sd20.iloc[i]) - px.iloc[i]) / px.iloc[i] * 10000)),
                'dist_extreme60_bp': float(((px.iloc[i] - lo60.iloc[i]) / px.iloc[i] * 10000) if d > 0 else ((hi60.iloc[i] - px.iloc[i]) / px.iloc[i] * 10000)),
                'ratio_vol_15_60': float(vol15.iloc[i] / vol60.iloc[i]), 'spread_bp': float(spr.iloc[i])}
    entries, non = [], []
    idx = list(b.index)
    for j, t in enumerate(idx):
        if j < 61: continue
        occupe = any(a <= t <= z for a, z in interv)
        if t in starts:
            d = 1 if starts[t] == 'buy' else -1
            r = row(j, d)
            if all(np.isfinite(v) for v in r.values()): entries.append({'barre_utc': str(t), 'direction': starts[t], **r})
        elif not occupe and 2 <= t.hour < 17:
            if abs(ret[15].iloc[j]) < 1e-9 or not np.isfinite(ret[15].iloc[j]): continue
            d = -1 if ret[15].iloc[j] > 0 else 1
            r = row(j, d)
            if all(np.isfinite(v) for v in r.values()): non.append({'barre_utc': str(t), 'direction_candidate': 'buy' if d > 0 else 'sell', **r})
    pd.DataFrame(entries).to_csv(OUT / 'EXTENDED_ENTRY_REGISTER.csv' if '018' in str(OUT) else OUT / 'ENTRY_DECISION_REGISTER.csv', index=False)
    pd.DataFrame(non).to_csv(OUT / 'EXTENDED_NON_ENTRY_REGISTER.csv' if '018' in str(OUT) else OUT / 'NON_ENTRY_REGISTER.csv', index=False)
    keys = [k for k in entries[0] if k not in ('barre_utc', 'direction')]
    disc = {}
    for k in keys:
        ev = np.array([e[k] for e in entries]); nv = np.array([n[k] for n in non])
        med = float(np.median(ev))
        # pouvoir discriminant simple: part des non-entrees au-dela de la mediane des entrees, dans le sens des entrees
        sens = 1 if med >= np.median(nv) else -1
        disc[k] = {'entrees_mediane': med, 'nonentrees_mediane': float(np.median(nv)),
                   'part_nonentrees_au_dela_mediane_entrees': float(np.mean(sens * nv >= sens * med)),
                   'entrees_p10': float(np.percentile(ev, 10)), 'entrees_p90': float(np.percentile(ev, 90))}
    out = {'n_entrees': len(entries), 'n_nonentrees': len(non), 'discrimination': disc,
           'lecture': 'part proche de 0.5 = aucun pouvoir; proche de 0 = les entrees occupent une queue extreme des non-entrees'}
    (OUT / 'DISCRIMINATION.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
