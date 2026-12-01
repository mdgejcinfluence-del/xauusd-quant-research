#!/usr/bin/env python3
"""MA-059 orchestration CI: dataset Kaggle MA-048 -> grille ->
univers candidats -> features -> outcomes moteur -> entrainement."""
import pathlib, subprocess, sys
LOGP = pathlib.Path('docs/checkpoints/MA_059/PHASE_LOG.txt'); LOGP.parent.mkdir(parents=True, exist_ok=True)
def log(*a):
    with open(LOGP, 'a') as f: f.write(' '.join(str(x) for x in a) + '\n')
    print(*a, flush=True)
log('demarrage MA-059')
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate(); u = api.config_values.get('username'); log('kaggle user:', u)
pathlib.Path('/tmp/ma048ds').mkdir(exist_ok=True)
try: api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path='/tmp/ma048ds', unzip=True, quiet=False)
except Exception as ex: log('ECHEC TELECHARGEMENT:', repr(ex)); raise
log('parquets:', len(list(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet'))))
for s in ['ma050_build_signal_events', 'ma051_build_continuation_events', 'ma059_build_candidate_entry_universe', 'ma059_build_entry_features',
          'ma059_label_engine_outcomes', 'ma059_build_detection_training_set', 'ma059_train_imitation_detector',
          'ma059_train_engine_outcome_selector', 'ma059_backtest_detected_entries', 'ma059_error_analysis']:
    log('===', s); r = subprocess.run([sys.executable, f'ci_tools/{s}.py'], capture_output=True, text=True)
    log(r.stdout[-3000:]); log(r.stderr[-2500:])
    if r.returncode: sys.exit(f'echec {s}')
log('MA-059 PHASE TERMINEE')
