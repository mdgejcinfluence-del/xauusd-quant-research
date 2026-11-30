#!/usr/bin/env python3
"""MA-057 orchestration CI: dataset Kaggle MA-048 -> signaux
MA-050/MA-051 regeneres -> atlas + transformations A-G."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_057/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
log('demarrage MA-057')
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
try:
    api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
except Exception as ex:
    log('ECHEC TELECHARGEMENT:', repr(ex)); raise
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma050_build_signal_events', 'ma051_build_continuation_events', 'ma057_build_post_signal_atlas', 'ma057_test_limit_entries',
          'ma057_test_timing_confirmation', 'ma057_test_retest_entries', 'ma057_engineer_payoffs', 'ma057_test_no_trade_filters', 'ma057_test_rescue_inventory']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-3000:]); log(r.stderr[-2000:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-057 PHASE TERMINEE')
