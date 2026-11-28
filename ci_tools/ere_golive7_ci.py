#!/usr/bin/env python3
"""GO-LIVE-007 (CI), gele seq539: conditionnement par le spread. Terciles du
spread relatif 5min -> amplitude et spread suivants; corpus Kaggle SHA-verifie,
decouverte <=2014 / validation 2015-2019."""
import hashlib, json, pathlib, sys
import pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_007'; OUT.mkdir(parents=True, exist_ok=True)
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
        recent = a.rolling(6).sum(); prior = a.shift(6).rolling(6).sum()
        rupt = (recent >= 2 * prior) & (prior > 0)
        med = a.median(); horizon = 12  # heure suivante = 12 barres
        nxt_vol, nxt_ret, durees = [], [], []
        idx = [i for i, v in enumerate(rupt) if v]
        avals = a.values; rvals = r.values
        for i in idx:
            if i + horizon < len(avals):
                nxt_vol.append(avals[i+1:i+1+horizon].mean()); nxt_ret.append(rvals[i+1:i+1+horizon].sum())
                d = next((j for j in range(1, 37) if i + j < len(avals) and avals[i+j] < med), 36)
                durees.append(d)
        import numpy as np
        row = {'partition': name, 'annee': y, 'segment': segment(y), 'ticks': int(len(df)), 'statut': 'OK',
               'n_ruptures': len(idx), 'vol_heure_suivante': float(np.mean(nxt_vol)) if nxt_vol else float('nan'),
               'vol_base': float(a.mean()), 'ret_heure_suivante': float(np.mean(nxt_ret)) if nxt_ret else float('nan'),
               'duree_retour_calme_barres': float(np.median(durees)) if durees else float('nan')}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-007: ruptures analysees", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive7_ci.py",
                 result=f"ruptures={row['n_ruptures']} vol_suivante={row['vol_heure_suivante']:.2f} vs base {row['vol_base']:.2f} duree_med={row['duree_retour_calme_barres']:.0f} barres",
                 evidence="docs/checkpoints/GO_LIVE_007/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_007_RUPTURES.csv', index=False)
    ACT.emit("GO-LIVE-007 terminee", mission=MISSION, engine="F", resource="docs/checkpoints/GO_LIVE_007/GO_LIVE_007_RUPTURES.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive4",
             next_="analyse des heures candidates par segment")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
