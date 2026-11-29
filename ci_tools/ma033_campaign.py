#!/usr/bin/env python3
"""MA-033 (gele seq602): campagne de variantes a un facteur autour de
REF-C. Moteur NumPy semantiquement identique au moteur de reference
(verifie: la baseline doit reproduire +14 058bp sur mars-septembre).
Decouverte janvier-juin, validation chronologique juillet-septembre."""
import hashlib, json, pathlib, sys, zipfile
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/MA_033'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]
VARIANTES = [
    ('V00_REF-C', dict(cap=5, stop=-60.0, cible=3.7, pas=7.8, seuil=15.0)),
    ('V01_STOP40', dict(cap=5, stop=-40.0, cible=3.7, pas=7.8, seuil=15.0)),
    ('V02_STOP80', dict(cap=5, stop=-80.0, cible=3.7, pas=7.8, seuil=15.0)),
    ('V03_CAP3', dict(cap=3, stop=-60.0, cible=3.7, pas=7.8, seuil=15.0)),
    ('V04_CAP8', dict(cap=8, stop=-60.0, cible=3.7, pas=7.8, seuil=15.0)),
    ('V05_CIBLE5', dict(cap=5, stop=-60.0, cible=5.0, pas=7.8, seuil=15.0)),
    ('V06_CIBLE7', dict(cap=5, stop=-60.0, cible=7.0, pas=7.8, seuil=15.0)),
    ('V07_PAS5', dict(cap=5, stop=-60.0, cible=3.7, pas=5.0, seuil=15.0)),
    ('V08_PAS12', dict(cap=5, stop=-60.0, cible=3.7, pas=12.0, seuil=15.0)),
    ('V09_REPLI25', dict(cap=5, stop=-60.0, cible=3.7, pas=7.8, seuil=25.0)),
    ('V10_REPLI40', dict(cap=5, stop=-60.0, cible=3.7, pas=7.8, seuil=40.0)),
    ('V11_SANS_STOP', dict(cap=5, stop=None, cible=3.7, pas=7.8, seuil=15.0)),
]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def simuler(bid, ask, temps, cap, stop, cible, pas, seuil):
    n = len(bid); mid = (bid + ask) / 2.0
    ret30 = np.full(n, np.nan); ret3 = np.full(n, np.nan)
    ret30[30:] = (mid[30:] / mid[:-30] - 1) * 10000
    ret3[3:] = (mid[3:] / mid[:-3] - 1) * 10000
    ete = np.array([pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') for t in temps])
    paniers, etat, debut, dd = [], None, None, 0.0
    for i in range(n):
        t = temps[i]
        if etat is not None and (t - temps[i-1]).total_seconds() > 600:
            s, e = etat; pm = float(np.mean(e))
            paniers.append((str(debut), s, len(e), float(s * (mid[i-1] / pm - 1) * 10000), dd, 1))
            etat = None; continue
        if etat is not None:
            s, e = etat; pm = float(np.mean(e))
            fl = s * (mid[i] / pm - 1) * 10000; dd = min(dd, fl)
            gain = s * ((bid[i] if s > 0 else ask[i]) / pm - 1) * 10000
            if gain >= cible or (stop is not None and fl <= stop):
                paniers.append((str(t), s, len(e), float(gain), dd, 0)); paniers[-1] = (str(debut), s, len(e), float(gain), dd, 0)
                etat = None; continue
            if len(e) < cap and -s * (mid[i] / e[-1] - 1) * 10000 >= pas:
                e.append(float(ask[i] if s > 0 else bid[i]))
            continue
        if i < 31: continue
        if not (4 <= t.hour + (3 if ete[i] else 2) < 19): continue
        if np.isnan(ret30[i]) or np.isnan(ret3[i]): continue
        s = 0
        if ret30[i] <= -seuil and ret3[i] >= 0: s = 1
        elif ret30[i] >= seuil and ret3[i] <= 0: s = -1
        if s: etat, debut, dd = (s, [float(ask[i] if s > 0 else bid[i])]), t, 0.0
    if etat is not None:
        s, e = etat; pm = float(np.mean(e))
        paniers.append((str(debut), s, len(e), float(s * (mid[-1] / pm - 1) * 10000), dd, 1))
    return paniers

def metriques(paniers, debut_min, debut_max):
    P = [p for p in paniers if debut_min <= p[0] < debut_max]
    if not P: return dict(paniers=0, pnl=0.0, dd=0.0, dangereux=0, ouverts=0, positions=0, pnl_net_couts=0.0)
    pnl = sum(p[3] for p in P); pos = sum(p[2] for p in P)
    return dict(paniers=len(P), pnl=round(pnl, 1), dd=round(min(p[4] for p in P), 1),
                dangereux=int(sum(p[4] < -100 for p in P)), ouverts=int(sum(p[5] for p in P)),
                positions=pos, pnl_net_couts=round(pnl - 1.5 * pos, 1))

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma033'); tmp.mkdir(exist_ok=True)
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
    resultats = {}
    for nom, cfg in VARIANTES:
        p = simuler(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, **cfg)
        r = {'decouverte_jan_juin': metriques(p, '2026-01-01', '2026-07-01'),
             'validation_juil_sept': metriques(p, '2026-07-01', '2026-10-01'),
             'controle_mars_sept': metriques(p, '2026-03-01', '2026-10-01')}
        resultats[nom] = r
        pd.DataFrame(p, columns=['debut', 'signe', 'n_positions', 'pnl_bp', 'dd_bp', 'ouvert']).to_csv(OUT / f'PANIERS_{nom}.csv', index=False)
        print(nom, json.dumps(r), flush=True)
    (OUT / 'CAMPAIGN_SUMMARY.json').write_text(json.dumps(resultats, indent=1))

if __name__ == '__main__':
    main()
