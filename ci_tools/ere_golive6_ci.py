#!/usr/bin/env python3
"""GO-LIVE-006 (CI), gele seq537: conditionnement par le spread. Terciles du
spread relatif 5min -> amplitude et spread suivants; corpus Kaggle SHA-verifie,
decouverte <=2014 / validation 2015-2019."""
import hashlib, json, pathlib, sys
import pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_006'; OUT.mkdir(parents=True, exist_ok=True)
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
        r = (b5.pct_change() * 10000).dropna()
        h = pd.DataFrame({'r': r}); h['up'] = h.r.clip(lower=0) ** 2; h['dn'] = h.r.clip(upper=0) ** 2
        g = h.resample('1h').agg({'r': 'sum', 'up': 'sum', 'dn': 'sum'}).dropna()
        ratio = (g['up'] + 0.01) / (g['dn'] + 0.01)
        nxt_r, nxt_a = g['r'].shift(-1), g['r'].shift(-1).abs()
        q1, q2 = ratio.quantile(1/3), ratio.quantile(2/3)
        hi, lo = ratio >= q2, ratio <= q1
        row = {'partition': name, 'annee': y, 'segment': segment(y), 'ticks': int(len(df)), 'statut': 'OK',
               'retnext_ratio_haut': float(nxt_r[hi].mean()), 'retnext_ratio_bas': float(nxt_r[lo].mean()),
               'volnext_ratio_haut': float(nxt_a[hi].mean()), 'volnext_ratio_bas': float(nxt_a[lo].mean()),
               'n_heures': int(len(g))}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-006: semivariance signee calculee", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive6_ci.py",
                 result=f"retnext haut/bas={row['retnext_ratio_haut']:.2f}/{row['retnext_ratio_bas']:.2f}bp volnext={row['volnext_ratio_haut']:.1f}/{row['volnext_ratio_bas']:.1f}bp",
                 evidence="docs/checkpoints/GO_LIVE_006/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_006_SEMIVAR.csv', index=False)
    ACT.emit("GO-LIVE-006 terminee", mission=MISSION, engine="F", resource="docs/checkpoints/GO_LIVE_006/GO_LIVE_006_SEMIVAR.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive4",
             next_="analyse des heures candidates par segment")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
