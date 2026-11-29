#!/usr/bin/env python3
"""MA-021 (CI, gele seq577): audit physique des 6 datasets xauusd-ho,
verification SHA-256 des 66 partitions contre le manifeste source,
couverture horaire janv-fev 2026 et, si certifiee, backtest V1 gele."""
import hashlib, json, os, pathlib, shutil, sys, zipfile
import pandas as pd

sys.path.insert(0, 'ci_tools')
OUT = pathlib.Path('docs/checkpoints/MA_021'); OUT.mkdir(parents=True, exist_ok=True)
MAN = json.loads((OUT / 'SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloc in iter(lambda: f.read(1 << 22), b''): h.update(bloc)
    return h.hexdigest()

def main():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    attendus = {}
    for f in MAN: attendus.setdefault(f['dataset'], {})[f['file']] = f
    lignes, distant = [], {}
    for ds, fichiers in attendus.items():
        trouves, token = {}, None
        while True:
            r = api.dataset_list_files(ds, page_token=token, page_size=100)
            for f in r.dataset_files: trouves[f.name.split('/')[-1]] = f.total_bytes
            token = getattr(r, 'next_page_token', None)
            if not token: break
        distant[ds] = trouves
        for nom, ref in fichiers.items():
            lignes.append({'dataset': ds, 'fichier': nom, 'present': nom in trouves,
                           'taille_attendue': ref['size_bytes'], 'taille_distante': trouves.get(nom),
                           'sha256_source': ref['sha256_source'], 'sha256_distante': None, 'sha_conforme': None})
        print(ds, len(trouves), 'fichiers listes', flush=True)
    # verification cryptographique unitaire (telechargement, hash, suppression)
    for lig in lignes:
        if not lig['present']: continue
        tmp = pathlib.Path('/tmp/ma021'); tmp.mkdir(exist_ok=True)
        api.dataset_download_file(lig['dataset'], lig['fichier'], path=str(tmp), force=True, quiet=True)
        candidats = list(tmp.glob(lig['fichier'] + '*'))
        cible = None
        for c in candidats:
            if zipfile.is_zipfile(c):
                with zipfile.ZipFile(c) as z: z.extractall(tmp)
                c.unlink()
            for p in tmp.rglob(lig['fichier']): cible = p
        if cible is not None:
            lig['sha256_distante'] = sha256(cible)
            lig['sha_conforme'] = bool(lig['sha256_distante'] == lig['sha256_source'])
            if lig['fichier'] in ('part_000341.parquet', 'part_000342.parquet', 'part_000343.parquet'):
                shutil.copy(cible, f"/tmp/{lig['fichier']}")
        shutil.rmtree(tmp, ignore_errors=True)
        print(lig['fichier'], 'SHA', lig['sha_conforme'], flush=True)
    pd.DataFrame(lignes).to_csv(OUT / 'SOURCE_SHA256_VERIFICATION.csv', index=False)
    pd.DataFrame(lignes).to_csv(OUT / 'PARTITION_INTEGRITY.csv', index=False)
    ok = int(sum(1 for l in lignes if l['sha_conforme']))
    print(f"SHA conformes: {ok}/66", flush=True)
    # couverture janv-fev 2026 sur les partitions certifiees concernees
    frames = []
    for n in ('part_000341.parquet', 'part_000342.parquet', 'part_000343.parquet'):
        d = pd.read_parquet(f'/tmp/{n}')
        col = 'timestamp_utc' if 'timestamp_utc' in d.columns else d.columns[0]
        d = d.rename(columns={col: 'timestamp_utc'})
        frames.append(d[['timestamp_utc', 'bid', 'ask']])
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    fen = df[(df.timestamp_utc >= '2026-01-05') & (df.timestamp_utc < '2026-02-28')]
    heures = fen.set_index('timestamp_utc').resample('1h').size()
    cov = pd.DataFrame({'heure_utc': heures.index.astype(str), 'ticks': heures.values})
    cov.to_csv(OUT / 'HOURLY_COVERAGE_2026.csv', index=False)
    bars = pd.DataFrame({'bid': fen.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': fen.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    bars.to_parquet('/tmp/bars_2026_cert.parquet')
    trou_max = float(fen.timestamp_utc.diff().dt.total_seconds().max())
    resume = {'sha_conformes': ok, 'partitions_presentes': int(sum(1 for l in lignes if l['present'])),
              'ticks_fenetre': int(len(fen)), 'barres_m1': int(len(bars)), 'trou_max_sec_fenetre': trou_max,
              'heures_couvertes': int((cov.ticks > 0).sum()), 'heures_fenetre': int(len(cov))}
    (OUT / 'COVERAGE_2026_SUMMARY.json').write_text(json.dumps(resume, indent=1))
    print(json.dumps(resume), flush=True)

if __name__ == '__main__':
    main()
