#!/usr/bin/env python3
"""EXP-TA-1 (local, gele seq547): experience DERIVEE DU TRADER.
Impulsions haussieres 1min >= d90 -> rendement +1/+3min (Mid) et PnL
executable d'achat (entree Ask, sortie Bid). Donnees: ticks Dukascopy
20-27 nov 2026, semaine d'activite du trader. Fenetres des 3 episodes
sous scenarios de fuseau (officiel: UNKNOWN, aucun retenu)."""
import glob, json, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRACEABILITY_001'); OUT.mkdir(parents=True, exist_ok=True)
EPISODES = ["04:05:31", "07:22:04", "10:19:39"]  # heures du dossier (fuseau UNKNOWN)

def load():
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-11-2*.parquet')):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        d = d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']]
        dfs.append(d)
    df = pd.concat(dfs).sort_values('ts')
    df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    return df.set_index('ts')

def main():
    df = load()
    res = {'source': 'EXP-TA-1 derivee de TA-1 (OBS-BASKET/OBS-ALLBUY/OBS-BIO)', 'jours': sorted({str(d)[:10] for d in df.index.normalize().unique()})}
    mid = (df.bid + df.ask) / 2
    b = pd.DataFrame({'mid': mid.resample('1min').last(), 'bid': df.bid.resample('1min').last(),
                      'ask': df.ask.resample('1min').last()}).dropna()
    r = (b['mid'].pct_change() * 10000).dropna(); b = b.loc[r.index]
    imp = r >= r.quantile(0.9)
    res['n_barres_1min'] = int(len(r)); res['n_impulsions'] = int(imp.sum())
    for h in (1, 3):
        res[f'continuation_{h}min_bp'] = float(r.shift(-h)[imp].mean())
        pnl = (b['bid'].shift(-h) - b['ask']) / b['mid'] * 10000
        res[f'pnl_achat_executable_{h}min_bp'] = float(pnl[imp].mean())
    # fenetres des episodes le 2026-11-27 sous scenarios de decalage (descriptif, aucun fuseau retenu)
    day = b.loc['2026-11-27']
    res['episodes_scenarios'] = {}
    for ep in EPISODES:
        hh, mm, ss = map(int, ep.split(':'))
        sc = {}
        for nom, dec in (('UTC', 0), ('GMT+2', -2), ('GMT+3', -3)):
            t = pd.Timestamp(f'2026-11-27 {hh+dec:02d}:{mm:02d}:{ss:02d}')
            w = day.loc[t - pd.Timedelta(minutes=2): t + pd.Timedelta(minutes=3)]
            if len(w) >= 3:
                sc[nom] = {'ret_1min_avant_bp': float((w['mid'].iloc[len(w)//2] / w['mid'].iloc[0] - 1) * 10000),
                           'ret_3min_apres_bp': float((w['mid'].iloc[-1] / w['mid'].iloc[len(w)//2] - 1) * 10000),
                           'spread_median_bp': float(((w['ask'] - w['bid']) / w['mid'] * 10000).median())}
        res['episodes_scenarios'][ep] = sc
    (OUT / 'EXP_TA1_RESULTS.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))

if __name__ == '__main__':
    main()
