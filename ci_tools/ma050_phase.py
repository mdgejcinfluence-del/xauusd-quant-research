#!/usr/bin/env python3
"""MA-050 orchestration CI: dataset Kaggle MA-048 -> chaine complete."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_050/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username')
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma050_build_signal_events', 'ma050_search_signal_candidates', 'ma050_backtest_signal_only', 'ma050_backtest_inventory_engine', 'ma050_stress_costs', 'ma050_capital_simulation', 'ma050_proxy_long_horizon']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-2500:]); log(r.stderr[-2500:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-050 PHASE TERMINEE')
