#!/usr/bin/env python3
"""MA-054 orchestration CI: dataset -> grilles MA-050/051 (regeneration
des evenements sources) -> univers -> backtests -> stress -> capital."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_054/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username')
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma050_build_signal_events', 'ma051_build_continuation_events', 'ma054_backtest_inventory_policy', 'ma054_stress_inventory_policy', 'ma054_capital_simulation']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-2500:]); log(r.stderr[-2500:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-054 PHASE TERMINEE')
