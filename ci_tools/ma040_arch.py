#!/usr/bin/env python3
"""MA-040 (seq618): architecture B — deux flux directionnels independants
(panier ACHAT et panier VENTE simultanes, parametres REF-C par flux),
memes partitions certifiees janvier-septembre 2026 que MA-039."""
import hashlib, json, pathlib, zipfile
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_040'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def simuler_dual(bid, ask, temps, cap=5, stop=-60.0, cible=3.7, pas=7.8, seuil=15.0):
    n = len(bid); mid = (bid + ask) / 2.0
    ret30 = np.full(n, np.nan); ret3 = np.full(n, np.nan)
    ret30[30:] = (mid[30:] / mid[:-30] - 1) * 10000
    ret3[3:] = (mid[3:] / mid[:-3] - 1) * 10000
    ete = np.array([pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') for t in temps])
    paniers = []
    etats = {1: None, -1: None}  # signe -> [entrees, debut, dd]
    def fermer(tfin, s, e, pnl, ouvert, stoppe, motif, debut, dd):
        prix = [p for p, _ in e]
        paniers.append({'debut': str(debut), 'fin': str(tfin), 'signe': s, 'n_positions': len(e),
                        'facteur_volume_total': float(len(e)), 'prix_moyen': float(np.mean(prix)),
                        'prix_premier': prix[0], 'prix_dernier': prix[-1], 'pnl_bp': float(pnl),
                        'dd_bp': float(dd), 'ouvert': ouvert, 'stop': bool(stoppe), 'motif': motif})
    for i in range(n):
        t = temps[i]
        for s in (1, -1):
            st = etats[s]
            if st is None: continue
            e, debut, dd = st
            if (t - temps[i-1]).total_seconds() > 600:
                pm = float(np.mean([p for p, _ in e]))
                fermer(temps[i-1], s, e, s * (mid[i-1] / pm - 1) * 10000, 1, False, 'censure_trou', debut, dd)
                etats[s] = None; continue
            pm = float(np.mean([p for p, _ in e]))
            fl = s * (mid[i] / pm - 1) * 10000; dd = min(dd, fl); st[2] = dd
            gain = s * ((bid[i] if s > 0 else ask[i]) / pm - 1) * 10000
            if gain >= cible:
                fermer(t, s, e, gain, 0, False, 'cible', debut, dd); etats[s] = None; continue
            if fl <= stop:
                fermer(t, s, e, gain, 0, True, 'stop', debut, dd); etats[s] = None; continue
            if len(e) < cap and -s * (mid[i] / e[-1][0] - 1) * 10000 >= pas:
                e.append((float(ask[i] if s > 0 else bid[i]), 1.0))
        if i < 31: continue
        if not (4 <= t.hour + (3 if ete[i] else 2) < 19): continue
        if np.isnan(ret30[i]) or np.isnan(ret3[i]): continue
        s = 0
        if ret30[i] <= -seuil and ret3[i] >= 0: s = 1
        elif ret30[i] >= seuil and ret3[i] <= 0: s = -1
        if s and etats[s] is None:
            etats[s] = [[(float(ask[i] if s > 0 else bid[i]), 1.0)], t, 0.0]
    for s, st in etats.items():
        if st is not None:
            e, debut, dd = st; pm = float(np.mean([p for p, _ in e]))
            fermer(temps[-1], s, e, s * (mid[-1] / pm - 1) * 10000, 1, False, 'censure_fin', debut, dd)
    return paniers

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma040'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(man[nom]['dataset'], nom, path=str(tmp), force=True, quiet=True)
        cible = None
        for c in list(tmp.glob(nom + '*')):
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(nom): cible = p
        assert sha256(cible) == man[nom]['sha256_source'], nom
        frames.append(pd.read_parquet(cible)[['timestamp_utc', 'bid', 'ask']]); cible.unlink()
        print(nom, 'SHA OK', flush=True)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    df = df[(df.timestamp_utc >= '2026-01-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    p = simuler_dual(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index)
    (OUT / '11_ARCHITECTURES').mkdir(parents=True, exist_ok=True)
    pd.DataFrame(p).to_csv(OUT / '11_ARCHITECTURES/PANIERS_ARCH_B_DUAL.csv', index=False)
    ms = [x for x in p if '2026-03-01' <= x['debut'] < '2026-10-01']
    print('ARCH-B paniers jan-sept:', len(p), '| mars-sept:', len(ms), 'pnl_bp mars-sept:', round(sum(x['pnl_bp'] for x in ms), 1), flush=True)
    (OUT / '11_ARCHITECTURES/ARCH_B_CONTROL.json').write_text(json.dumps(
        {'paniers_jan_sept': len(p), 'paniers_mars_sept': len(ms), 'pnl_bp_mars_sept': round(sum(x['pnl_bp'] for x in ms), 1)}))

if __name__ == '__main__':
    import traceback
    try: main()
    except Exception:
        OUT.mkdir(parents=True, exist_ok=True); (OUT / 'CI_ERROR_LOG.txt').write_text(traceback.format_exc()); raise
