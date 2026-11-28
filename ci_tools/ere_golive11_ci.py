#!/usr/bin/env python3
"""GO-LIVE-011 (CI), gele seq545: conditionnement par le spread. Terciles du
spread relatif 5min -> amplitude et spread suivants; corpus Kaggle SHA-verifie,
decouverte <=2014 / validation 2015-2019."""
import hashlib, json, pathlib, sys
import pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_011'; OUT.mkdir(parents=True, exist_ok=True)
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
        b5 = mid.resample('5min').last().dropna()
        r = (b5.pct_change() * 10000).dropna(); a = r.abs()
        raf = (a >= a.quantile(0.9)).values; av = a.values
        import numpy as np
        def decay(mask_idx):
            out = []
            for h in (1, 2, 3):
                vals = [av[i + h] for i in mask_idx if i + h < len(av)]
                out.append(float(np.mean(vals)) if vals else float('nan'))
            return out
        singles = [i for i in range(1, len(av) - 3) if raf[i] and not raf[i-1] and not raf[i+1]]
        doubles = [i for i in range(1, len(av) - 3) if raf[i] and raf[i+1] and not raf[i-1]]
        ds, dd = decay(singles), decay(doubles)
        row = {'partition': name, 'annee': y, 'segment': segment(y), 'ticks': int(len(df)), 'statut': 'OK',
               'n_simples': len(singles), 'n_doubles': len(doubles),
               'vol_simple_p1': ds[0], 'vol_simple_p2': ds[1], 'vol_simple_p3': ds[2],
               'vol_double_p1': dd[0], 'vol_double_p2': dd[1], 'vol_double_p3': dd[2],
               'ratio_p1': dd[0]/ds[0], 'ratio_p2': dd[1]/ds[1], 'ratio_p3': dd[2]/ds[2]}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-011: decroissance post-rafale calculee", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive11_ci.py",
                 result=f"ratios double/simple p1/p2/p3={row['ratio_p1']:.2f}/{row['ratio_p2']:.2f}/{row['ratio_p3']:.2f} (n simples={row['n_simples']}, doubles={row['n_doubles']})",
                 evidence="docs/checkpoints/GO_LIVE_011/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_011_SEQUENCES.csv', index=False)
    ACT.emit("GO-LIVE-011 terminee", mission=MISSION, engine="F", resource="docs/checkpoints/GO_LIVE_011/GO_LIVE_011_SEQUENCES.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive4",
             next_="analyse des heures candidates par segment")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
