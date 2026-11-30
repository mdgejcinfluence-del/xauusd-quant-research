#!/usr/bin/env python3
"""MA-048 phase B (CI): telecharge le dataset Kaggle normalise puis
enchaine alignement, features/signaux, evaluation et moteur."""
import os, pathlib, subprocess, sys
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username')
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
api.dataset_download_files(f'{u}/ma048-hfm-ticks-normalized', path='/tmp/ma048ds', unzip=True, quiet=False)
print('dataset telecharge:', sorted(p.name for p in pathlib.Path('/tmp/ma048ds').glob('*'))[:5])
for script in ['ma048_align_statement_ticks', 'ma048_build_tick_features', 'ma048_evaluate_tick_trigger', 'ma048_run_tick_engine_backtest', 'ma048_proxy_robustness']:
    print('===', script, flush=True)
    r = subprocess.run([sys.executable, f'ci_tools/{script}.py'])
    if r.returncode: sys.exit(f'echec {script}')
