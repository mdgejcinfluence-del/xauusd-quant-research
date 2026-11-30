#!/usr/bin/env python3
"""MA-041 (seq621): paniers REF-C avec caracteristiques d'entree
(information disponible a la decision uniquement) pour la recherche
de selection. Controle REF-C mars-septembre obligatoire."""
import hashlib, json, pathlib, zipfile, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma039_baskets import simuler, sha256

OUT = pathlib.Path('docs/checkpoints/MA_041'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(1, 9)]

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma041'); tmp.mkdir(exist_ok=True)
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
    bid, ask, temps = bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index
    mid = (bid + ask) / 2.0
    ret30 = pd.Series(mid).pct_change(30).to_numpy() * 10000
    ret3 = pd.Series(mid).pct_change(3).to_numpy() * 10000
    vol60 = pd.Series(np.log(mid)).diff().rolling(60).std().to_numpy() * 10000
    spread = (ask - bid) / mid * 10000
    ete = np.array([pd.Timestamp('2026-03-29') <= t.normalize() <= pd.Timestamp('2026-10-25') for t in temps])
    heure_srv = np.array([t.hour + (3 if e else 2) for t, e in zip(temps, ete)]) % 24
    idx = {str(t): i for i, t in enumerate(temps)}
    paniers = simuler(bid, ask, temps)
    lignes = []
    for x in paniers:
        i = idx[x['debut']]
        lignes.append({**x, 'ret30_abs': abs(ret30[i]), 'ret3_abs': abs(ret3[i]), 'vol60': vol60[i],
                       'spread_bp': spread[i], 'heure_serveur': int(heure_srv[i])})
    P = pd.DataFrame(lignes)
    (OUT/'05_ENTRY_RESEARCH').mkdir(parents=True, exist_ok=True)
    P.to_csv(OUT/'05_ENTRY_RESEARCH/PANIERS_REF_C_FEATURES.csv', index=False)
    ms = P[(P.debut >= '2026-03-01')]
    controle = {'paniers_mars_sept': int(len(ms)), 'pnl_bp': round(float(ms.pnl_bp.sum()), 1),
                'controle_ok': bool(len(ms) == 4045 and abs(ms.pnl_bp.sum() - 14057.5) < 1.0)}
    (OUT/'05_ENTRY_RESEARCH/ENTRY_CONTROL.json').write_text(json.dumps(controle, indent=1))
    print(controle, flush=True)

if __name__ == '__main__':
    import traceback
    try: main()
    except Exception:
        (OUT/'CI_ERROR_LOG.txt').write_text(traceback.format_exc()); raise
