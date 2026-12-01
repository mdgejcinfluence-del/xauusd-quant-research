#!/usr/bin/env python3
"""MA-068 orchestration CI."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_068/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
log('demarrage MA-068')
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
try: api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
except Exception as ex: log('ECHEC TELECHARGEMENT:', repr(ex)); raise
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma068_collect_external', 'ma068_hfm_overlap_cost', 'ma068_build_candidates', 'ma068_replay_2026']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-2800:]); log(r.stderr[-2500:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-068 PHASE TERMINEE')
