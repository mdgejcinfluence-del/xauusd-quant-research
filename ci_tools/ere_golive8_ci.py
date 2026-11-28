#!/usr/bin/env python3
"""GO-LIVE-008 (CI), gele seq541: conditionnement par le spread. Terciles du
spread relatif 5min -> amplitude et spread suivants; corpus Kaggle SHA-verifie,
decouverte <=2014 / validation 2015-2019."""
import hashlib, json, pathlib, sys
import pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_008'; OUT.mkdir(parents=True, exist_ok=True)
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
        cnt = df['bid'].resample('5min').count().reindex(b5.index).fillna(0)
        r = (b5.pct_change() * 10000).dropna(); b5 = b5.loc[r.index]; cnt = cnt.loc[r.index]; a = r.abs()
        q1v, q2v = a.quantile(1/3), a.quantile(2/3)
        calme, agite = a <= q1v, a >= q2v
        act_hi = cnt >= cnt.quantile(2/3)
        nxt = a.shift(-1)
        def gain(mask_regime):
            hi_ = nxt[mask_regime & act_hi].mean(); lo_ = nxt[mask_regime & ~act_hi].mean()
            return float(hi_), float(lo_)
        gc = gain(calme); ga = gain(agite)
        # transitions calme->agite et duree des episodes agites
        av = a.values; durees, vol_apres_trans = [], []
        i = 1
        while i < len(av):
            if av[i] >= q2v and av[i-1] <= q1v:
                j = i
                while j < len(av) and av[j] >= q2v: j += 1
                durees.append(j - i)
                if i + 12 < len(av): vol_apres_trans.append(av[i:i+12].mean())
                i = j
            else: i += 1
        import numpy as np
        row = {'partition': name, 'annee': y, 'segment': segment(y), 'ticks': int(len(df)), 'statut': 'OK',
               'gain_activite_calme': gc[0] - gc[1], 'gain_activite_agite': ga[0] - ga[1],
               'volnext_calme_forteact': gc[0], 'volnext_calme_faibleact': gc[1],
               'volnext_agite_forteact': ga[0], 'volnext_agite_faibleact': ga[1],
               'n_transitions': len(durees), 'duree_episode_agite_barres': float(np.median(durees)) if durees else float('nan'),
               'vol_heure_apres_transition': float(np.mean(vol_apres_trans)) if vol_apres_trans else float('nan'), 'vol_base': float(a.mean())}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("GO-LIVE-008: interactions regime x activite calculees", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive8_ci.py",
                 result=f"gain calme={row['gain_activite_calme']:.2f} agite={row['gain_activite_agite']:.2f}bp duree_ep={row['duree_episode_agite_barres']:.0f} barres transitions={row['n_transitions']}",
                 evidence="docs/checkpoints/GO_LIVE_008/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_008_INTERACTIONS.csv', index=False)
    ACT.emit("GO-LIVE-008 terminee", mission=MISSION, engine="F", resource="docs/checkpoints/GO_LIVE_008/GO_LIVE_008_INTERACTIONS.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_golive4",
             next_="analyse des heures candidates par segment")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
