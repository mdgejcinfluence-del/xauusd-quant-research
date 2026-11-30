#!/usr/bin/env python3
"""MA-048 etape A (orchestration CI). Voir STAGE_LOG.txt pour le diagnostic."""
import json, os, pathlib, time, traceback
LOG = pathlib.Path('docs/checkpoints/MA_048/STAGE_LOG.txt')
def log(*a):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, 'a') as f: f.write(' '.join(str(x) for x in a) + "\n")
    print(*a, flush=True)
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    log('import KaggleApi OK')
except Exception:
    log(traceback.format_exc()); raise
FID = '161w3z9fN1FY4qwmfqNjcF4ICofLaH_6x'
TAILLE = 950768533; MD5 = '55e3293f69f400e4ec48bb95623ba4bc'
SLUG = 'ma048-hfm-tick-stage'; DS_SLUG = 'ma048-hfm-ticks-v2'
WORK = pathlib.Path('/tmp/ma048_kernel'); WORK.mkdir(parents=True, exist_ok=True)

NOTEBOOK_CODE = r'''
import subprocess, sys, hashlib, json, pathlib
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'gdown', 'pyarrow'], check=False)
import gdown, numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
FID = '161w3z9fN1FY4qwmfqNjcF4ICofLaH_6x'; TAILLE = 950768533; MD5A = '55e3293f69f400e4ec48bb95623ba4bc'
src = pathlib.Path('/kaggle/working/ticks.csv')
if not src.exists():
    gdown.download(id=FID, output=str(src), quiet=False)
taille = src.stat().st_size
h = hashlib.md5()
with open(src, 'rb') as f:
    for bloc in iter(lambda: f.read(1 << 23), b''): h.update(bloc)
print('taille', taille, 'md5', h.hexdigest())
assert taille == TAILLE and h.hexdigest() == MD5A, 'integrite du fichier telecharge non conforme'
outdir = pathlib.Path('/kaggle/working')  # racine: seuls les fichiers racine sont recuperables via kernels_output
writers = {}; stats = {'lignes': 0, 'bid_vide': 0, 'ask_vide': 0, 'valides_apres_ffill': 0, 'spread_echantillon': []}
dernier_bid = dernier_ask = np.nan; tmin = tmax = None
raw_head = src.read_text(errors='ignore')[:2000]
pathlib.Path('/kaggle/working/head_sample.txt').write_text(raw_head)
import re
m = re.search(r':\d{2}\.\d+', raw_head)
FMT = '%Y.%m.%d %H:%M:%S.%f' if m else '%Y.%m.%d %H:%M:%S'
print('format timestamp detecte:', FMT)
lecteur = pd.read_csv(src, sep=None, engine='python', chunksize=1_000_000, dtype=str)
for chunk in lecteur:
    cols = {c.lower().strip('<> '): c for c in chunk.columns}
    def col(*noms):
        for n in noms:
            if n in cols: return cols[n]
        return None
    _dc, _tc = col('date'), col('time')
    _serie_ts = (chunk[_dc].astype(str) + ' ' + chunk[_tc].astype(str)) if (_dc and _tc) else chunk[col('time', 'date')]
    d = pd.DataFrame({'ts': pd.to_datetime(_serie_ts, format=FMT, errors='coerce'),
                      'bid_raw': pd.to_numeric(chunk[col('bid')], errors='coerce'),
                      'ask_raw': pd.to_numeric(chunk[col('ask')], errors='coerce'),
                      'last_raw': pd.to_numeric(chunk[col('last')], errors='coerce') if col('last') else np.nan,
                      'volume_raw': pd.to_numeric(chunk[col('volume')], errors='coerce') if col('volume') else np.nan,
                      'flags': pd.to_numeric(chunk[col('flags')], errors='coerce') if col('flags') else np.nan})
    d = d.dropna(subset=['ts']).sort_values('ts', kind='stable')
    stats['lignes'] += len(d); stats['bid_vide'] += int(d.bid_raw.isna().sum()); stats['ask_vide'] += int(d.ask_raw.isna().sum())
    d['bid'] = d.bid_raw.ffill(); d['ask'] = d.ask_raw.ffill()
    if not np.isnan(dernier_bid): d.loc[d.bid.isna(), 'bid'] = dernier_bid
    if not np.isnan(dernier_ask): d.loc[d.ask.isna(), 'ask'] = dernier_ask
    d['bid'] = d.bid.ffill(); d['ask'] = d.ask.ffill()
    if len(d): dernier_bid, dernier_ask = d.bid.iloc[-1], d.ask.iloc[-1]
    d['spread'] = d.ask - d.bid; d['mid'] = (d.bid + d.ask) / 2  # apres ffill seulement
    valide = d.dropna(subset=['bid', 'ask']); stats['valides_apres_ffill'] += len(valide)
    stats['spread_echantillon'].extend(valide.spread.iloc[::50].tolist())
    tmin = d.ts.min() if tmin is None else min(tmin, d.ts.min()); tmax = d.ts.max() if tmax is None else max(tmax, d.ts.max())
    d['jour'] = d.ts.dt.strftime('%Y-%m-%d')
    for jour, g in d.groupby('jour'):
        table = pa.Table.from_pandas(g.drop(columns=['jour']), preserve_index=False)
        if jour not in writers: writers[jour] = pq.ParquetWriter(outdir / f'hfm_ticks_{jour}.parquet', table.schema, compression='zstd')
        writers[jour].write_table(table)
for w in writers.values(): w.close()
ech = np.array(stats.pop('spread_echantillon'))
stats.update({'debut': str(tmin), 'fin': str(tmax), 'jours': len(writers),
              'spread_percentiles': {f'p{q}': float(np.percentile(ech, q)) for q in (1, 25, 50, 75, 99)} if len(ech) else {},
              'spread_median_echantillon': float(np.median(ech)) if len(ech) else None,
              'taille_csv': taille, 'md5_csv': h.hexdigest()})
pathlib.Path('/kaggle/working/validation.json').write_text(json.dumps(stats, indent=1, default=str))
assert stats['lignes'] > 1000000, 'aucune ligne parsee: format inattendu, voir head_sample.txt'
print(stats)
'''

def main():
    api = KaggleApi(); api.authenticate(); log('authenticate OK')
    username = api.config_values.get('username'); log('username:', username)
    nb = {'nbformat': 4, 'nbformat_minor': 5, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}},
          'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': NOTEBOOK_CODE.splitlines(True)}]}
    (WORK / 'ma048_stage.ipynb').write_text(json.dumps(nb))
    (WORK / 'kernel-metadata.json').write_text(json.dumps({'id': f'{username}/{SLUG}', 'title': 'MA048 HFM tick stage',
        'code_file': 'ma048_stage.ipynb', 'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
        'enable_gpu': False, 'enable_internet': True, 'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []}))
    log('kernels_push:', api.kernels_push(str(WORK)))
    slug = f'{username}/{SLUG}'
    for i in range(300):
        time.sleep(60); st = api.kernels_status(slug); etat = str(getattr(st, 'status', st))
        print('statut kernel:', etat, flush=True)
        if 'complete' in etat.lower(): break
        if 'error' in etat.lower() or 'cancel' in etat.lower():
            sortie_e = pathlib.Path('/tmp/ma048_kernel_err'); sortie_e.mkdir(exist_ok=True)
            try:
                api.kernels_output(slug, path=str(sortie_e))
                for f in sorted(sortie_e.rglob('*')):
                    if f.is_file():
                        log('sortie kernel (echec):', f.name)
                        if f.suffix in ('.txt', '.log', '.json'): log(f.read_text(errors='ignore')[-3000:])
                        if f.name == 'head_sample.txt': pathlib.Path('docs/checkpoints/MA_048/HEAD_SAMPLE.txt').write_text(f.read_text(errors='ignore')[:2000])
            except Exception as e: log('kernels_output echec:', e)
            raise SystemExit(f'kernel en echec: {etat}')
    sortie = pathlib.Path('/tmp/ma048_kernel_out'); sortie.mkdir(exist_ok=True)
    api.kernels_output(slug, path=str(sortie))
    fichiers = sorted(sortie.rglob('*'))
    log('sorties kernel:', [(f.name, f.stat().st_size) for f in fichiers if f.is_file()])
    assert len([f for f in fichiers if f.suffix == '.parquet']) >= 40, 'parquets journaliers absents des sorties kernel'
    val = [f for f in fichiers if f.name == 'validation.json']
    assert val, 'validation.json absent des sorties kernel'
    stats = json.loads(val[0].read_text()); print(stats)
    dossier = pathlib.Path('/tmp/ma048_dataset'); dossier.mkdir(exist_ok=True)
    for f in fichiers:
        if f.is_file() and (f.suffix == '.parquet' or f.name in ('validation.json', 'head_sample.txt')):
            (dossier / f.name).write_bytes(f.read_bytes())
    (dossier / 'dataset-metadata.json').write_text(json.dumps({'title': 'MA048 HFM ticks normalized',
        'id': f'{username}/{DS_SLUG}', 'licenses': [{'name': 'CC0-1.0'}]}))
    log('creation dataset:', api.dataset_create_new(str(dossier), public=False, quiet=False))
    lf = api.dataset_list_files(f'{username}/{DS_SLUG}')
    log('fichiers dataset apres creation:', [(f.name, getattr(f, 'total_bytes', None)) for f in lf.files][:60])
    assert len([f for f in lf.files if f.name.endswith('.parquet')]) >= 40, 'dataset Kaggle incomplet apres creation'
    pathlib.Path('docs/checkpoints/MA_048').mkdir(parents=True, exist_ok=True)
    pathlib.Path('docs/checkpoints/MA_048/VALIDATION_KERNEL.json').write_text(json.dumps(stats, indent=1, default=str))
    tete = [f for f in fichiers if f.name == 'head_sample.txt']
    if tete: pathlib.Path('docs/checkpoints/MA_048/HEAD_SAMPLE.txt').write_text(tete[0].read_text(errors='ignore')[:2000])
    log('dataset prive pret:', f'{username}/{DS_SLUG}')

if __name__ == '__main__':
    try: main()
    except BaseException:
        log(traceback.format_exc()); raise
