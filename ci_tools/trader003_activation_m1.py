#!/usr/bin/env python3
"""MISSION 016 (gele seq563): declencheur M1 — entrees reelles contre
barres M1 eligibles sans entree, fenetre tick 20-27 nov 2026, UTC+2.
Variables passe uniquement a la cloture de barre; horizons <= 60min
pour porter la couverture a ~30 episodes alignes."""
import csv, glob, json, pathlib, datetime as dt
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRADER_003_016'); OUT.mkdir(parents=True, exist_ok=True)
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
    # intervalles paniers en UTC (releve UTC+2)
    interv = [(min(t['o'] for t in g) - dt.timedelta(hours=2), max(t['c'] for t in g) - dt.timedelta(hours=2)) for g in eps]
    starts = [(min(t['o'] for t in g) - dt.timedelta(hours=2), g[0]['type']) for g in eps]
    dfs = []
    for f in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-11-2*.parquet')):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts'); mid = (df.bid + df.ask) / 2
    b = mid.resample('1min').ohlc().dropna()
    logr = np.log(b.close / b.close.shift(1)) * 10000
    def feats(i, signe):
        px = b.close.iloc[i]
        return {'ret1': float(signe * (px / b.close.iloc[i-1] - 1) * 10000), 'ret3': float(signe * (px / b.close.iloc[i-3] - 1) * 10000),
                'ret5': float(signe * (px / b.close.iloc[i-5] - 1) * 10000), 'ret10': float(signe * (px / b.close.iloc[i-10] - 1) * 10000),
                'ret15': float(signe * (px / b.close.iloc[i-15] - 1) * 10000), 'ret30': float(signe * (px / b.close.iloc[i-30] - 1) * 10000),
                'ret60': float(signe * (px / b.close.iloc[i-60] - 1) * 10000),
                'vol15': float(logr.iloc[i-15:i].std()), 'vol60': float(logr.iloc[i-60:i].std()),
                'corps1': float(signe * (b.close.iloc[i] / b.open.iloc[i] - 1) * 10000)}
    entry_rows, entry_idx = [], set()
    for ts, typ in starts:
        barre = pd.Timestamp(ts).floor('min')
        if barre not in b.index: continue
        i = b.index.get_loc(barre)
        if i < 61: continue
        signe = 1 if typ == 'buy' else -1
        f = feats(i, signe)
        if f: entry_rows.append({'debut_utc': str(barre), 'direction': typ, **f}); entry_idx.add(i)
    def occupe(i):
        t = b.index[i]
        return any(a <= t <= z for a, z in interv)
    elig = []
    for i in range(61, len(b)):
        t = b.index[i]
        if not (2 <= t.hour < 17): continue  # fenetre serveur 04h-19h = 02h-17h UTC (approx par heure UTC)
        if occupe(i) or i in entry_idx: continue
        elig.append(i)
    keys = ['ret1', 'ret3', 'ret5', 'ret10', 'ret15', 'ret30', 'ret60', 'vol15', 'vol60', 'corps1']
    comp = {}
    for k in keys:
        ev = np.array([r[k] for r in entry_rows])
        # temoins: meme variable signee selon la direction opposee au mouvement (achat si baisse): signe = -sign(ret) implicite via ret signe brut
        comp[k] = {'entrees_mediane': float(np.median(ev)), 'entrees_p10': float(np.percentile(ev, 10)), 'entrees_p90': float(np.percentile(ev, 90)),
                   'part_entrees_negatives': float(np.mean(ev < 0))}
    # regles candidates: activation contraire si ret signe (direction du trade) <= -seuil
    regles = {}
    for k in ('ret5', 'ret15', 'ret30', 'ret60'):
        for seuil in (5, 10, 15, 20, 25, 30):
            tp = sum(1 for r in entry_rows if r[k] <= -seuil)
            fa = 0
            for i in elig:
                # activation candidate dans les deux directions: baisse -> achat, hausse -> vente
                r_brut15 = float((b.close.iloc[i] / b.close.iloc[i - int(k[3:])] - 1) * 10000)
                if abs(r_brut15) >= seuil: fa += 1
            regles[f'{k}<=-{seuil}bp'] = {'rappel_entrees': tp / max(len(entry_rows), 1), 'fausses_activations_eligibles': int(fa), 'n_eligibles': len(elig)}
    out = {'n_episodes_alignes': len(entry_rows), 'n_barres_eligibles_sans_entree': len(elig),
           'distributions_entrees': comp, 'regles_candidates': regles, 'episodes': entry_rows,
           'limites': "direction des temoins non observable: les fausses activations comptent toute barre eligible dont le mouvement brut depasse le seuil; fenetre UTC approximee par heure entiere"}
    (OUT / 'M1_TRIGGER_ANALYSIS.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({'n_episodes_alignes': len(entry_rows), 'n_eligibles': len(elig), 'distributions_entrees': comp}, indent=1, ensure_ascii=False))
    print(json.dumps(regles, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
