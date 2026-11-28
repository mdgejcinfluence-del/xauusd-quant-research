#!/usr/bin/env python3
"""GO-LIVE-005 (CI), gele seq536: conditionnement par le spread. Terciles du
spread relatif 5min -> amplitude et spread suivants; corpus Kaggle SHA-verifie,
decouverte <=2014 / validation 2015-2019."""
import hashlib, json, pathlib, sys
import pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_005'; OUT.mkdir(parents=True, exist_ok=True)
ACT = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
MISSION = 'M-877d24f6dc927e1a'

def segment(y): return 'decouverte' if y <= 2014 else 'validation'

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
    for name in chosen:
        y = int(str(inv[name]['timestamp_min_footer'])[:4]); meta = mig[name]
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
        df = df.set_index('ts'); mid = (df.bid + df.ask) / 2
        b = pd.DataFrame({'mid': mid.resample('5min').last(), 'bid': df.bid.resample('5min').last(),
                          'ask': df.ask.resample('5min').last()}).dropna()
        r = (b['mid'].pct_change() * 10000).dropna(); b = b.loc[r.index]; a = r.abs()
        spr = (b['ask'] - b['bid']) / b['mid'] * 10000
        q1, q2 = spr.quantile(1/3), spr.quantile(2/3)
        hi, lo = spr >= q2, spr <= q1
        row = {'partition': name, 'annee': y, 'segment': segment(y), 'ticks': int(len(df)), 'statut': 'OK',
               'volnext_spread_haut': float(a.shift(-1)[hi].mean()), 'volnext_spread_bas': float(a.shift(-1)[lo].mean()),
               'spread_suivant_haut': float(spr.shift(-1)[hi].mean()), 'spread_suivant_bas': float(spr.shift(-1)[lo].mean()),
               'spread_median_bp': float(spr.median())}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-005: conditionnement spread calcule", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive5_ci.py",
                 result=f"volnext haut/bas={row['volnext_spread_haut']:.2f}/{row['volnext_spread_bas']:.2f}bp spread_suivant={row['spread_suivant_haut']:.2f}/{row['spread_suivant_bas']:.2f}bp",
                 evidence="docs/checkpoints/GO_LIVE_005/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_005_SPREAD.csv', index=False)
    ACT.emit("GO-LIVE-005 terminee", mission=MISSION, engine="F", resource="docs/checkpoints/GO_LIVE_005/GO_LIVE_005_SPREAD.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive4",
             next_="analyse des heures candidates par segment")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
