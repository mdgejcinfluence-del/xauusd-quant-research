#!/usr/bin/env python3
"""GO-LIVE-003 (CI), gele seq533: reversion post-impulsion a plus grande marge.
Horizons executables 15/30 min, seuils d90/d99, corpus Kaggle SHA-verifie,
segments decouverte <=2014 / validation 2015-2019. Activite emise en direct."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_003'; OUT.mkdir(parents=True, exist_ok=True)
ACT = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
MISSION = 'M-877d24f6dc927e1a'

def segment(y): return 'decouverte' if y <= 2014 else 'validation'

def rev_pnl(b, r, mask, h_bars):
    up = mask & (r > 0); dn = mask & (r < 0)
    pnl_up = (b['bid'] - b['ask'].shift(-h_bars)) / b['mid'] * 10000
    pnl_dn = (b['bid'].shift(-h_bars) - b['ask']) / b['mid'] * 10000
    return pd.concat([pnl_up[up], pnl_dn[dn]]).dropna()

def metrics(df):
    df = df.set_index('ts')
    mid = (df.bid + df.ask) / 2
    b = pd.DataFrame({'mid': mid.resample('5min').last(), 'bid': df.bid.resample('5min').last(),
                      'ask': df.ask.resample('5min').last()}).dropna()
    r = (b['mid'].pct_change() * 10000).dropna(); b = b.loc[r.index]; a = r.abs()
    o = {}
    for q, tag in ((0.9, 'd90'), (0.99, 'd99')):
        mask = a >= a.quantile(q)
        o[f'n_{tag}'] = int(mask.sum())
        for h, htag in ((3, '15m'), (6, '30m')):
            v = rev_pnl(b, r, mask, h)
            o[f'pnl_rev_{tag}_{htag}_bp'] = float(v.mean()) if len(v) else float('nan')
            o[f'ntrades_{tag}_{htag}'] = int(len(v))
    return o

def main():
    mig = json.loads(pathlib.Path('reports/meta_alpha/kaggle_migration/STATE.json').read_text())['uploaded']
    inv = {p['name']: p for p in json.loads(pathlib.Path('reports/meta_alpha/INVENTORY_348_EXHAUSTIVE.json').read_text())['partitions']}
    by_year = {}
    for name in mig:
        y = int(str(inv[name]['timestamp_min_footer'])[:4])
        if 2010 <= y <= 2019: by_year.setdefault(y, []).append(name)
    chosen = []
    for y in sorted(by_year):
        ps = sorted(by_year[y]); chosen.append(ps[0])
        if len(ps) > 2: chosen.append(ps[len(ps) // 2])
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate(); user = api.config_values.get('username')
    rows = []
    csv_p = OUT / 'GO_LIVE_003_PARTITION_METRICS.csv'
    if csv_p.exists():
        rows = [r for r in pd.read_csv(csv_p).to_dict('records') if r.get('statut') == 'OK']
    done = {r['partition'] for r in rows}
    for name in chosen:
        if name in done: continue
        y = int(str(inv[name]['timestamp_min_footer'])[:4]); meta = mig[name]
        ACT.emit("GO-LIVE-003: telechargement Kaggle SHA-verifie", status="EN_COURS", mission=MISSION, engine="F",
                 resource=name, command=f"dataset_download_file {meta['batch']}/{name}", next_="reversion 15/30min d90/d99")
        api.dataset_download_file(f"{user}/{meta['batch']}", name, path='/tmp', force=True, quiet=True)
        local = pathlib.Path(f'/tmp/{name}')
        if not local.exists() or hashlib.sha256(local.read_bytes()).hexdigest() != meta['sha256']:
            import zipfile
            zp = pathlib.Path(f'/tmp/{name}.zip')
            if zp.exists():
                with zipfile.ZipFile(zp) as z: z.extractall('/tmp')
        if not local.exists() or hashlib.sha256(local.read_bytes()).hexdigest() != meta['sha256']:
            rows.append({'partition': name, 'annee': y, 'segment': segment(y), 'statut': 'SHA_KO'}); continue
        df = pd.read_parquet(local)
        low = {c.lower(): c for c in df.columns}
        ts_c = next(low[k] for k in ('timestamp_utc', 'timestamp', 'ts', 'time', 'date') if k in low)
        df = df.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']]
        df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
        m = metrics(df); m.update(partition=name, annee=y, segment=segment(y), ticks=int(len(df)), statut='OK')
        rows.append(m); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-003: metriques calculees", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive3_ci.py",
                 result=f"d90_15m={m['pnl_rev_d90_15m_bp']:.2f} d90_30m={m['pnl_rev_d90_30m_bp']:.2f} d99_15m={m['pnl_rev_d99_15m_bp']:.2f} d99_30m={m['pnl_rev_d99_30m_bp']:.2f} bp",
                 evidence="docs/checkpoints/GO_LIVE_003/", next_="partition suivante puis decision de cycle")
        pd.DataFrame(rows).to_csv(csv_p, index=False)
    ACT.emit("GO-LIVE-003 terminee", mission=MISSION, engine="F", resource=str(csv_p),
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive3",
             next_="analyse par l'agent et choix du cycle suivant (sans message humain)")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
