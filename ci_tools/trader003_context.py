#!/usr/bin/env python3
"""TRADER-003 Phase 3+5 (seq549): contexte marche des episodes disponibles
(ticks Dukascopy 20-27 nov 2026) et premiere experience discriminante.
Question: les entrees suivent-elles un mouvement CONTRAIRE (achat sur repli /
vente sur rebond, coherent avec les ajouts contre-prix) plutot qu'une
continuation? Comparaison aux memes heures sans entree (base, memes jours).
Fuseau: heures du releve comparees telles quelles aux ticks UTC (decalage
inconnu consigne; aucun fuseau retenu)."""
import csv, glob, json, pathlib
import numpy as np, pandas as pd

R = pathlib.Path('docs/checkpoints/TRADER_003')
fmt = '%Y.%m.%d %H:%M:%S'

def main():
    trades = list(csv.DictReader(open(R / 'trades_certified.csv')))
    import datetime as dt
    for t in trades:
        t['o'] = dt.datetime.strptime(t['open_time'], fmt); t['c'] = dt.datetime.strptime(t['close_time'], fmt)
        t['size'] = float(t['size']); t['open_price'] = float(t['open_price'])
    trades.sort(key=lambda t: t['o'])
    episodes, cur, cur_end = [], [], None
    for t in trades:
        if cur and t['o'] > cur_end: episodes.append(cur); cur, cur_end = [], None
        cur.append(t); cur_end = max(cur_end or t['c'], t['c'])
    if cur: episodes.append(cur)
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-11-2*.parquet')):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts'); mid = (df.bid + df.ask) / 2
    b1 = mid.resample('1min').last().dropna()
    r15 = (b1 / b1.shift(15) - 1) * 10000  # rendement 15min signe, bp
    rows, base = [], []
    rng = np.random.default_rng(7)
    for g in episodes:
        t0 = g[0]['o']
        if t0 < b1.index.min() or t0 > b1.index.max(): continue
        signe = 1 if g[0]['type'] == 'buy' else -1
        avant = r15.get(pd.Timestamp(t0), np.nan)
        if pd.notna(avant):
            rows.append({'debut': g[0]['open_time'], 'direction': g[0]['type'], 'n': len(g),
                         'ret15_avant_signe_bp': float(signe * avant)})
    allv = r15.dropna()
    for _ in range(2000):
        t = allv.index[rng.integers(0, len(allv))]
        signe = 1 if rng.random() > 0.5 else -1
        base.append(float(signe * allv.get(t)))
    out = {'episodes_avec_contexte': len(rows),
           'part_contre_prix_avant_entree': float(np.mean([r['ret15_avant_signe_bp'] < 0 for r in rows])) if rows else None,
           'ret15_signe_median_episodes_bp': float(np.median([r['ret15_avant_signe_bp'] for r in rows])) if rows else None,
           'ret15_signe_median_base_aleatoire_bp': float(np.median(base)),
           'limites': ["fuseau releve vs UTC des ticks: inconnu; comparaison faite a decalage nul, a titre descriptif",
                       "couverture ticks: 20-27 nov 2026 seulement; les episodes sept-oct 2026 n'ont pas de contexte tick disponible (corpus certifie s'arrete au 30 sept 2026, jour d'ouverture du compte)"],
           'episodes': rows}
    (R / 'MARKET_CONTEXT_RECONSTRUCTION.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != 'episodes'}, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
