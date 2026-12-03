#!/usr/bin/env python3
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/RISQUE_DEFINI/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
log('demarrage RISQUE DEFINI points 1-2')
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
except Exception as ex:
    log('ECHEC AUTH KAGGLE:', repr(ex)); raise
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
try: api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
except Exception as ex: log('ECHEC TELECHARGEMENT:', repr(ex)); raise
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
r = subprocess.run([sys.executable, 'ci_tools/risque_defini.py'], capture_output=True, text=True)
log(r.stdout[-4000:]); log(r.stderr[-2500:])
if r.returncode: sys.exit('echec strategie_suivi')
log('SUIVI PHASE TERMINEE')
