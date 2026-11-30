#!/usr/bin/env python3
"""MA-048 phase B (CI): telecharge le dataset Kaggle normalise puis
enchaine alignement, features/signaux, evaluation et moteur.
Journalise chaque etape dans docs/checkpoints/MA_048/PHASEB_LOG.txt."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_048/PHASEB_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
    lf = api.dataset_list_files(f'{u}/ma048-hfm-ticks-normalized')
    log('fichiers dataset distants:', [(f.name, getattr(f, 'total_bytes', None)) for f in lf.files][:60])
    pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
    api.dataset_download_files(f'{u}/ma048-hfm-ticks-normalized', path='/tmp/ma048ds', unzip=True, quiet=False)
    for z in pathlib.Path('/tmp/ma048ds').glob('*.zip'):
        import zipfile; zipfile.ZipFile(z).extractall('/tmp/ma048ds'); log('zip extrait:', z.name)
    log('fichiers dataset:', [f.name for f in sorted(pathlib.Path('/tmp/ma048ds').glob('*'))][:6], 'parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
except Exception:
    import traceback; log(traceback.format_exc()); raise
for script in ['ma048_align_statement_ticks', 'ma048_build_tick_features', 'ma048_evaluate_tick_trigger', 'ma048_run_tick_engine_backtest', 'ma048_proxy_robustness']:
    log('===', script)
    r = subprocess.run([sys.executable, f'ci_tools/{script}.py'], capture_output=True, text=True)
    log(r.stdout[-3000:]); log(r.stderr[-3000:])
    if r.returncode: sys.exit(f'echec {script}')
log('PHASE B TERMINEE')
