#!/usr/bin/env python3
"""MA-058 orchestration CI: dataset Kaggle MA-048 -> grille ->
inventaire/normalisation/alignement -> replay aveugle -> comparaison."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_058/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
log('demarrage MA-058')
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
try: api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
except Exception as ex: log('ECHEC TELECHARGEMENT:', repr(ex)); raise
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma050_build_signal_events', 'ma058_inventory_trader003_data', 'ma058_normalize_trader003_entries',
          'ma058_align_entries_to_market', 'ma058_forced_entry_replay', 'ma058_compare_trader_vs_engine', 'ma058_attribute_performance_gap']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-3000:]); log(r.stderr[-2500:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-058 PHASE TERMINEE')
