#!/usr/bin/env python3
"""MA-023 (CI, gele seq581): REF-A et REF-C inchanges sur le corpus
certifie mars-septembre 2026 (partitions 343-348, SHA reverifies).
Fenetre serveur 04h-19h appliquee avec le fuseau saisonnier etabli:
UTC+2 jusqu'au 28 mars, UTC+3 du 29 mars au 30 septembre."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd

sys.path.insert(0, 'ci_tools')
OUT = pathlib.Path('docs/checkpoints/MA_023'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = ['part_000343.parquet', 'part_000344.parquet', 'part_000345.parquet', 'part_000346.parquet', 'part_000347.parquet', 'part_000348.parquet']
STEP, TARGET, MAXPOS = 7.8, 3.7, 14

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 22), b''): h.update(bloc)
    return h.hexdigest()


def dans_fenetre(t):
    off = 3 if pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') else 2
    h_serveur = t.hour + off
    return 4 <= h_serveur < 19

def simulate(b, scenario):
    mid = (b.bid + b.ask) / 2
    ret30 = (mid / mid.shift(30) - 1) * 10000
    ret3 = (mid / mid.shift(3) - 1) * 10000
    paniers, cur = [], None
    for i in range(31, len(b)):
        t = b.index[i]
        prix_bid, prix_ask = float(b.bid.iloc[i]), float(b.ask.iloc[i])
        m = (prix_bid + prix_ask) / 2
        if (t - b.index[i-1]).total_seconds() > 600:
            if cur is not None:
                s0 = cur['signe']; w0 = sum(p0 for p0, _ in cur['pos']) / len(cur['pos'])
                m0 = float(mid.iloc[i-1]); cur.update({'fin': None, 'pnl_bp': float(s0 * (m0 / w0 - 1) * 10000), 'ouvert': 1, 'stop': False})
                paniers.append(cur); cur = None
            continue
        if cur is not None:
            s = cur['signe']
            wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
            flottant = s * (m / wavg - 1) * 10000
            cur['dd'] = min(cur['dd'], flottant)
            sortie = prix_bid if s > 0 else prix_ask
            gain = s * (sortie / wavg - 1) * 10000
            stop = scenario == 'C' and flottant <= -60
            if gain >= TARGET or stop:
                cur.update({'fin': str(t), 'pnl_bp': float(gain), 'ouvert': 0, 'stop': bool(stop)})
                paniers.append(cur); cur = None; continue
            maxpos = 5 if scenario == 'C' else MAXPOS
            if len(cur['pos']) < maxpos:
                dernier = cur['pos'][-1][0]
                if -s * (m / dernier - 1) * 10000 >= STEP:
                    cur['pos'].append((prix_ask if s > 0 else prix_bid, t))
            continue
        if not dans_fenetre(t): continue
        r30, r3 = ret30.iloc[i], ret3.iloc[i]
        if pd.isna(r30) or pd.isna(r3): continue
        s = 0
        if r30 <= -15 and r3 >= 0: s = 1
        elif r30 >= 15 and r3 <= 0: s = -1
        if s:
            cur = {'debut': str(t), 'signe': s, 'pos': [(prix_ask if s > 0 else prix_bid, t)], 'dd': 0.0}
    if cur is not None:
        s = cur['signe']; wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
        m = float(mid.iloc[-1])
        cur.update({'fin': None, 'pnl_bp': float(s * (m / wavg - 1) * 10000), 'ouvert': 1, 'stop': False})
        paniers.append(cur)
    return paniers

def resume(nom, paniers):
    if not paniers: return {'scenario': nom, 'paniers': 0}
    f = [p for p in paniers if not p['ouvert']]; o = [p for p in paniers if p['ouvert']]
    pnl = np.array([p['pnl_bp'] for p in paniers])
    return {'scenario': nom, 'paniers': len(paniers), 'fermes': len(f), 'ouverts': len(o),
            'pnl_total_bp': float(pnl.sum()), 'pnl_median_fermes_bp': float(np.median([p['pnl_bp'] for p in f])) if f else None,
            'dd_flottant_min_bp': float(min(p['dd'] for p in paniers)),
            'positions_max': int(max(len(p['pos']) for p in paniers)),
            'duree_moyenne_min': float(np.mean([(pd.Timestamp(p['fin']) - pd.Timestamp(p['debut'])).total_seconds() / 60 for p in f])) if f else None}

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames, controles = [], []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma023'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'], nom, path=str(tmp), force=True, quiet=True)
        cible = None
        for c in list(tmp.glob(nom + '*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible = p
        conforme = sha256(cible) == man[nom]['sha256_source']
        d = pd.read_parquet(cible)
        controles.append({'partition': nom, 'sha_conforme': conforme, 'lignes': int(len(d)),
                          'debut': str(d.timestamp_utc.min()), 'fin': str(d.timestamp_utc.max())})
        print(nom, 'SHA', conforme, len(d), 'ticks', flush=True)
        frames.append(d[['timestamp_utc', 'bid', 'ask']])
        cible.unlink()
    pd.DataFrame(controles).to_csv(OUT / 'PARTITION_CONTROL_MAR_SEP.csv', index=False)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df = df[(df.timestamp_utc >= '2026-03-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    print('barres M1 mars-sept:', len(bars), flush=True)
    resultats = {}
    for sc in ('A', 'C'):
        p = simulate(bars, sc)
        r = resume(sc, p); resultats[sc] = r
        P = pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in p])
        P.to_csv(OUT / f'PANIERS_REF_{sc}_MAR_SEP.csv', index=False)
        P['mois'] = pd.to_datetime(P.debut).dt.strftime('%Y-%m')
        mensuel = {m: {'paniers': int(len(g)), 'fermes': int((g.ouvert == 0).sum()), 'pnl_bp': float(g.pnl_bp.sum()),
                       'dd_min_bp': float(g.dd.min()), 'positions': int(g.n_positions.sum())} for m, g in P.groupby('mois')}
        resultats[sc + '_mensuel'] = mensuel
        print(sc, json.dumps(r, ensure_ascii=False), flush=True)
    (OUT / 'BACKTEST_MAR_SEP_SUMMARY.json').write_text(json.dumps(resultats, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
