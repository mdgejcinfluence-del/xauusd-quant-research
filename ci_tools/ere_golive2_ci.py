#!/usr/bin/env python3
"""GO-LIVE-002 (CI), protocole gele seq531: reversion post-impulsion, corpus
Kaggle verifie (SHA-256 contre la migration certifiee), segments decouverte
<=2014 / validation 2015-2019. Metriques Mid + PnL executable de reversion
(spreads observes uniquement). Evenements d'activite reels emis au fil de l'eau."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/GO_LIVE_002'; OUT.mkdir(parents=True, exist_ok=True)
ACT = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
MISSION = 'M-877d24f6dc927e1a'

def segment(y): return 'decouverte' if y <= 2014 else 'validation'

def metrics(df):
    df = df.set_index('ts')
    mid = (df.bid + df.ask) / 2
    b = pd.DataFrame({'mid': mid.resample('5min').last(),
                      'bid': df.bid.resample('5min').last(),
                      'ask': df.ask.resample('5min').last()}).dropna()
    r = (b['mid'].pct_change() * 10000).dropna()
    b = b.loc[r.index]; a = r.abs()
    imp = a >= a.quantile(0.9)
    o = {'n_impulsions': int(imp.sum())}
    o['continuation_mid_bp'] = float((r.shift(-1) * np.sign(r))[imp].mean())
    # reversion executable: apres impulsion haussiere, vendre au Bid puis racheter a l'Ask (barre suiv.)
    up = imp & (r > 0); dn = imp & (r < 0)
    pnl_up = (b['bid'] - b['ask'].shift(-1)) / b['mid'] * 10000
    pnl_dn = (b['bid'].shift(-1) - b['ask']) / b['mid'] * 10000
    vals = pd.concat([pnl_up[up], pnl_dn[dn]]).dropna()
    o['pnl_reversion_executable_bp'] = float(vals.mean()); o['n_trades_reversion'] = int(len(vals))
    o['spread_aux_impulsions_bp'] = float(((b['ask'] - b['bid']) / b['mid'] * 10000)[imp].median())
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
    for name in chosen:
        y = int(str(inv[name]['timestamp_min_footer'])[:4]); meta = mig[name]
        ACT.emit("telechargement partition Kaggle (SHA verifie)", status="EN_COURS", mission=MISSION,
                 engine="F", resource=name, command=f"dataset_download_file {meta['batch']}/{name}", next_="calcul post-impulsion")
        api.dataset_download_file(f"{user}/{meta['batch']}", name, path='/tmp', force=True, quiet=True)
        local = pathlib.Path(f'/tmp/{name}')
        if not local.exists() or hashlib.sha256(local.read_bytes()).hexdigest() != meta['sha256']:
            import zipfile
            zp = pathlib.Path(f'/tmp/{name}.zip')
            if zp.exists():
                with zipfile.ZipFile(zp) as z: z.extractall('/tmp')
        h = hashlib.sha256(local.read_bytes()).hexdigest() if local.exists() else ''
        if h != meta['sha256']:
            ACT.emit("partition rejetee (SHA non conforme)", status="ECHEC", mission=MISSION, engine="A",
                     resource=name, error="sha256 != migration certifiee", correction="partition exclue, aucune substitution")
            rows.append({'partition': name, 'annee': y, 'segment': segment(y), 'statut': 'SHA_KO'}); continue
        df = pd.read_parquet(local)
        low = {c.lower(): c for c in df.columns}
        ts_c = next(low[k] for k in ('timestamp_utc', 'timestamp', 'ts', 'time', 'date') if k in low)
        df = df.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']]
        df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
        m = metrics(df); m.update(partition=name, annee=y, segment=segment(y), ticks=int(len(df)), statut='OK')
        rows.append(m); local.unlink(missing_ok=True)
        ACT.emit("metriques post-impulsion calculees", mission=MISSION, engine="F", resource=name,
                 command="python3 ci_tools/ere_golive2_ci.py",
                 result=f"continuation={m['continuation_mid_bp']:.2f}bp pnl_rev_exec={m['pnl_reversion_executable_bp']:.2f}bp n={m['n_impulsions']}",
                 evidence="docs/checkpoints/GO_LIVE_002/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'GO_LIVE_002_PARTITION_METRICS.csv', index=False)
    ACT.emit("campagne GO-LIVE-002 terminee", mission=MISSION, engine="F",
             resource="docs/checkpoints/GO_LIVE_002/GO_LIVE_002_PARTITION_METRICS.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')}/{len(rows)} partitions OK",
             evidence="commit du workflow ere_golive2", next_="verdict par segments (registre)")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
