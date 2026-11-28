#!/usr/bin/env python3
"""EXP-T3-2 (CI), gele seq550: geometrie grille du TRADER-003 hors echantillon.
Parametres mesures sur le releve: pas 7.8bp, cible panier +3.7bp, sans stop,
max 13 ajouts, lots egaux. Declencheur neutre: 1 panier buy + 1 sell par jour
UTC. Barres 1min Bid/Ask du corpus Kaggle verifie (2015-2019)."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/TRADER_003'; OUT.mkdir(parents=True, exist_ok=True)
ACT = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
STEP, TARGET, MAXADD = 7.8, 3.7, 13

def simulate(b, direction):
    """b: DataFrame 1min (mid,bid,ask) un jour. Retourne paniers fermes/ouvert."""
    res = []
    entries = []  # (prix executable d'entree, )
    entry_px = (lambda row: row.ask) if direction == 'buy' else (lambda row: row.bid)
    exit_px = (lambda row: row.bid) if direction == 'buy' else (lambda row: row.ask)
    sgn = 1 if direction == 'buy' else -1
    last_add = None
    for _, row in b.iterrows():
        if not entries:
            entries = [entry_px(row)]; last_add = entries[0]; continue
        wavg = float(np.mean(entries))
        pnl = sgn * (exit_px(row) - wavg) / wavg * 10000
        if pnl >= TARGET:
            res.append({'pnl_bp': float(pnl), 'n_pos': len(entries), 'ouvert': 0}); entries = []
            continue
        adverse = -sgn * (row.mid - last_add) / last_add * 10000
        if adverse >= STEP and len(entries) <= MAXADD:
            entries.append(entry_px(row)); last_add = row.mid
    if entries:
        row = b.iloc[-1]; wavg = float(np.mean(entries))
        res.append({'pnl_bp': float(sgn * (exit_px(row) - wavg) / wavg * 10000), 'n_pos': len(entries), 'ouvert': 1})
    return res

def main():
    mig = json.loads(pathlib.Path('reports/meta_alpha/kaggle_migration/STATE.json').read_text())['uploaded']
    inv = {p['name']: p for p in json.loads(pathlib.Path('reports/meta_alpha/INVENTORY_348_EXHAUSTIVE.json').read_text())['partitions']}
    by_year = {}
    for name in mig:
        y = int(str(inv[name]['timestamp_min_footer'])[:4])
        if 2015 <= y <= 2019: by_year.setdefault(y, []).append(name)
    chosen = []
    for y in sorted(by_year):
        ps = sorted(by_year[y]); chosen.append(ps[len(ps) // 2])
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
            rows.append({'partition': name, 'annee': y, 'statut': 'SHA_KO'}); continue
        df = pd.read_parquet(local)
        low = {c.lower(): c for c in df.columns}
        ts_c = next(low[k] for k in ('timestamp_utc', 'timestamp', 'ts', 'time', 'date') if k in low)
        df = df.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']]
        df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None); df = df.set_index('ts')
        b = pd.DataFrame({'mid': ((df.bid + df.ask) / 2).resample('1min').last(),
                          'bid': df.bid.resample('1min').last(), 'ask': df.ask.resample('1min').last()}).dropna()
        paniers = []
        for day, g in b.groupby(b.index.normalize()):
            if len(g) < 120: continue
            paniers += simulate(g, 'buy'); paniers += simulate(g, 'sell')
        p = pd.DataFrame(paniers)
        row = {'partition': name, 'annee': y, 'statut': 'OK', 'n_paniers': len(p),
               'fermes': int((p.ouvert == 0).sum()), 'pnl_median_fermes_bp': float(p[p.ouvert == 0].pnl_bp.median()) if (p.ouvert == 0).any() else None,
               'pnl_median_ouverts_bp': float(p[p.ouvert == 1].pnl_bp.median()) if (p.ouvert == 1).any() else None,
               'ajouts_max': int(p.n_pos.max() - 1) if len(p) else 0,
               'part_ajouts_max_atteint': float((p.n_pos > MAXADD).mean()) if len(p) else 0}
        rows.append(row); local.unlink(missing_ok=True)
        ACT.emit("EXP-T3-2: geometrie grille simulee (hors echantillon)", mission="M-47e5ea8298d96be9", engine="G",
                 resource=name, command="python3 ci_tools/ere_t3_grid_ci.py",
                 result=f"paniers={row['n_paniers']} fermes={row['fermes']} pnl_fermes_med={row['pnl_median_fermes_bp']}bp pnl_ouverts_med={row['pnl_median_ouverts_bp']}bp",
                 evidence="docs/checkpoints/TRADER_003/", next_="partition suivante")
        pd.DataFrame(rows).to_csv(OUT / 'EXP_T3_2_RESULTS.csv', index=False)
    ACT.emit("EXP-T3-2 terminee", mission="M-47e5ea8298d96be9", engine="G", resource="docs/checkpoints/TRADER_003/EXP_T3_2_RESULTS.csv",
             result=f"{sum(1 for r in rows if r.get('statut')=='OK')} partitions OK", evidence="commit workflow ere_t3grid", next_="verdict T3-H1 au registre")
    print('termine', len(rows))

if __name__ == '__main__':
    main()
