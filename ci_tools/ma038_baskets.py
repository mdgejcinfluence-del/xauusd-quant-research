#!/usr/bin/env python3
"""MA-038 (gele seq612): rejeu REF-C mars-septembre 2026 avec prix
moyen pondere de chaque panier, pour la reconstruction financiere.
Controle obligatoire: le total doit reproduire +14 058bp (MA-023)."""
import hashlib, json, pathlib, sys, zipfile
import pandas as pd

sys.path.insert(0, 'ci_tools')
from ma023_backtest import simulate
OUT = pathlib.Path('docs/checkpoints/MA_038'); OUT.mkdir(parents=True, exist_ok=True)
PARTS = [f'part_00034{i}.parquet' for i in range(3, 9)]

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in PARTS:
        tmp = pathlib.Path('/tmp/ma038'); tmp.mkdir(exist_ok=True)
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
    df = df[(df.timestamp_utc >= '2026-03-01') & (df.timestamp_utc < '2026-10-01')]
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    paniers = simulate(bars, 'C')
    lignes = []
    for x in paniers:
        prix = [p for p, _ in x['pos']]
        lignes.append({'debut': x['debut'], 'fin': x['fin'], 'signe': x['signe'], 'n_positions': len(prix),
                       'prix_moyen': sum(prix) / len(prix), 'prix_premier': prix[0], 'prix_dernier': prix[-1],
                       'pnl_bp': x['pnl_bp'], 'dd_bp': x['dd'], 'ouvert': x['ouvert'], 'stop': x.get('stop', False)})
    P = pd.DataFrame(lignes)
    P.to_csv(OUT / 'PANIERS_REF_C_PRIX.csv', index=False)
    total = float(P.pnl_bp.sum())
    print(f"paniers={len(P)} total_bp={total:.1f} (controle attendu ~14058)", flush=True)
    (OUT / 'BASKETS_CONTROL.json').write_text(json.dumps({'paniers': int(len(P)), 'pnl_total_bp': total, 'controle_ok': abs(total - 14057.5) < 1.0}, indent=1))

if __name__ == '__main__':
    main()
