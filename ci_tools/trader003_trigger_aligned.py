#!/usr/bin/env python3
"""MISSION 013 (local, gele seq556): conditions d'entree alignees.
Fuseau etabli par appariement de prix: heure du releve = UTC+2 (erreur
mediane 0,79bp). Episodes de la fenetre 20-27 nov 2026 alignes en UTC;
variables gelees avant entree vs temoins (memes jours, tirage sans remise
d'heures sans premiere entree, meme direction tiree): rendement signe
directionnel 5/15/60min, volatilite 60min, distance a l'extreme 4h."""
import csv, glob, json, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRADER_003_013')
fmt = '%Y.%m.%d %H:%M:%S'
import datetime as dt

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
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-11-2*.parquet')):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts'); mid = (df.bid + df.ask) / 2
    b1 = mid.resample('1min').last().dropna()
    logr = np.log(b1 / b1.shift(1)) * 10000
    def features(ts_utc, signe):
        if ts_utc not in b1.index: return None
        i = b1.index.get_loc(ts_utc)
        if i < 250: return None
        px = b1.iloc[i]
        return {'ret5_signe': float(signe * (px / b1.iloc[i-5] - 1) * 10000),
                'ret15_signe': float(signe * (px / b1.iloc[i-15] - 1) * 10000),
                'ret60_signe': float(signe * (px / b1.iloc[i-60] - 1) * 10000),
                'vol60_bp': float(logr.iloc[i-60:i].std()),
                'dist_extreme4h_bp': float(signe * (px / (b1.iloc[i-240:i].max() if signe > 0 else b1.iloc[i-240:i].min()) - 1) * 10000)}
    rows, used = [], set()
    for g in eps:
        t0 = g[0]['o'] - dt.timedelta(hours=2)  # releve UTC+2 -> UTC
        if not (b1.index.min() <= pd.Timestamp(t0) <= b1.index.max()): continue
        signe = 1 if g[0]['type'] == 'buy' else -1
        f = features(pd.Timestamp(t0), signe)
        if f: rows.append({'debut_releve': g[0]['open_time'], 'direction': g[0]['type'], **f}); used.add(pd.Timestamp(t0).floor('h'))
    rng = np.random.default_rng(11)
    ctrl = []
    cand = [t for t in b1.index if t.floor('h') not in used]
    for _ in range(300):
        ts = cand[rng.integers(0, len(cand))]; signe = 1 if rng.random() > 0.5 else -1
        f = features(ts, signe)
        if f: ctrl.append(f)
    keys = ['ret5_signe', 'ret15_signe', 'ret60_signe', 'vol60_bp', 'dist_extreme4h_bp']
    comp = {k: {'episodes_med': float(np.median([r[k] for r in rows])), 'temoins_med': float(np.median([c[k] for c in ctrl])),
                'part_episodes_positive': float(np.mean([r[k] > 0 for r in rows]))} for k in keys}
    out = {'n_episodes_alignes': len(rows), 'n_temoins': len(ctrl), 'comparaison': comp, 'episodes': rows,
           'avertissement': "n faible: descriptif discriminant, pas une identification; a repliquer si davantage de ticks alignes deviennent disponibles"}
    (OUT / 'ENTRY_TRIGGER_ALIGNED.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({'n_episodes_alignes': len(rows), 'comparaison': comp}, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
