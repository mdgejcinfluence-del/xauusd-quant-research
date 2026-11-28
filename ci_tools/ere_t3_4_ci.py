#!/usr/bin/env python3
"""EXP-T3-4 (CI), gele seq554: grille adaptative (pas indexe volatilite 1h) vs fixe.
Meme geometrie mesuree (pas 7.8bp, cible +3.7bp, sans stop, max 13 ajouts).
Risque par panier: drawdown flottant max, duree, exposition. Bid/Ask 1min,
corpus Kaggle verifie; decouverte 2015-2016, validation 2017-2019."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
OUT = R / 'docs/checkpoints/TRADER_003_012'; OUT.mkdir(parents=True, exist_ok=True)
ACT = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
STEP, TARGET, MAXADD, REPLI = 7.8, 3.7, 13, 15.0
ADAPT = {'on': False, 'vol_med': 1.0}

def run_basket(day, direction, start_i):
    sgn = 1 if direction == 'buy' else -1
    ep = (lambda r: r.ask) if direction == 'buy' else (lambda r: r.bid)
    xp = (lambda r: r.bid) if direction == 'buy' else (lambda r: r.ask)
    entries = [ep(day.iloc[start_i])]; last_add = day.iloc[start_i].mid; min_pnl = 0.0; bars = 0
    for j in range(start_i + 1, len(day)):
        row = day.iloc[j]; bars += 1
        wavg = float(np.mean(entries)); pnl = sgn * (xp(row) - wavg) / wavg * 10000
        min_pnl = min(min_pnl, pnl)
        if pnl >= TARGET:
            return {'pnl_bp': float(pnl), 'ouvert': 0, 'dd_max_bp': float(-min_pnl), 'duree_min': bars, 'n_pos': len(entries)}
        step = STEP * (min(max(getattr(row, 'vol_ratio', 1.0), 0.4), 3.0) if ADAPT['on'] else 1.0)
        if -sgn * (row.mid - last_add) / last_add * 10000 >= step and len(entries) <= MAXADD:
            entries.append(ep(row)); last_add = row.mid
    row = day.iloc[-1]; wavg = float(np.mean(entries))
    return {'pnl_bp': float(sgn * (xp(row) - wavg) / wavg * 10000), 'ouvert': 1, 'dd_max_bp': float(-min_pnl), 'duree_min': bars, 'n_pos': len(entries)}

def simulate_day(day, mode):
    out = []
    r15 = (day.mid / day.mid.shift(15) - 1) * 10000
    started = set()
    for i in range(len(day)):
        for direction in ('buy', 'sell'):
            if direction in started: continue
            go = (mode == 'neutre' and i == 0) or (mode == 'repli' and i >= 15 and
                 ((direction == 'buy' and r15.iloc[i] <= -REPLI) or (direction == 'sell' and r15.iloc[i] >= REPLI)))
            if go:
                b = run_basket(day, direction, i); b.update(mode=mode, direction=direction)
                out.append(b); started.add(direction)
    return out

def main():
    mig = json.loads(pathlib.Path('reports/meta_alpha/kaggle_migration/STATE.json').read_text())['uploaded']
    inv = {p['name']: p for p in json.loads(pathlib.Path('reports/meta_alpha/INVENTORY_348_EXHAUSTIVE.json').read_text())['partitions']}
    by_year = {}
    for name in mig:
        y = int(str(inv[name]['timestamp_min_footer'])[:4])
        if 2015 <= y <= 2019: by_year.setdefault(y, []).append(name)
    chosen = [sorted(ps)[len(ps) // 2] for y, ps in sorted(by_year.items())]
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate(); user = api.config_values.get('username')
    rows, all_baskets = [], []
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
        seg = 'decouverte' if y <= 2016 else 'validation'
        paniers = []
        b['vol1h'] = b.mid.pct_change().abs().rolling(60).mean()
        med_vol = b['vol1h'].median()
        b['vol_ratio'] = b['vol1h'] / med_vol
        for day, g in b.groupby(b.index.normalize()):
            if len(g) < 200: continue
            ADAPT['on'] = False; paniers += simulate_day(g.reset_index(drop=True), 'neutre')
            ADAPT['on'] = True
            pa = simulate_day(g.reset_index(drop=True), 'neutre')
            for x in pa: x['mode'] = 'adaptatif'
            paniers += pa
        for p in paniers: p.update(partition=name, annee=y, segment=seg)
        all_baskets += paniers
        rows.append({'partition': name, 'annee': y, 'segment': seg, 'statut': 'OK', 'n_paniers': len(paniers)})
        local.unlink(missing_ok=True)
        ACT.emit("EXP-T3-4: fixe vs adaptatif sur partition", mission="M-47e5ea8298d96be9", engine="G",
                 resource=name, command="python3 ci_tools/ere_t3_3_ci.py", result=f"{len(paniers)} paniers ({seg})",
                 evidence="docs/checkpoints/TRADER_003_012/", next_="partition suivante")
        pd.DataFrame(all_baskets).to_csv(OUT / 'EXP_T3_4_BASKETS.csv', index=False)
    pd.DataFrame(rows).to_csv(OUT / 'EXP_T3_4_PARTITIONS.csv', index=False)
    ACT.emit("EXP-T3-4 terminee", mission="M-47e5ea8298d96be9", engine="G", resource="docs/checkpoints/TRADER_003_012/EXP_T3_4_BASKETS.csv",
             result=f"{len(all_baskets)} paniers au total", evidence="commit workflow ere_t33", next_="analyse comparative et risque")
    print('termine', len(rows), len(all_baskets))

if __name__ == '__main__':
    main()
