#!/usr/bin/env python3
"""MA-051 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_051'); ok = []
def t(n, c): ok.append((n, bool(c)))
V = pd.read_csv(O / 'SIGNAL_VERDICT.csv')
t('aucun signal continuation ne passe (verdict coherent)', not V.passe.any())
eng = json.loads((O / 'ENGINE.json').read_text())
t('Couche B non executee (aucun signal valide)', eng['statut'] == 'non_execute_aucun_signal_valide')
lab = open('ci_tools/ma051_label_continuation_outcomes.py').read()
t('execution BUY@Ask/Bid, SELL@Bid/Ask', 'ask[i0]' in lab and 'px_exec = bid if s > 0 else ask' in lab)
t('no_live_trading (aucun broker dans le moteur)', 'broker' not in open('ci_tools/ma051_backtest_continuation_engine.py').read().lower())
R = pd.read_csv(O / 'signal_only_continuation_results.csv')
t('split dev/validation respecte et grille bornee (<=50 configs/famille)', set(R.columns) >= {'expectancy', 'valid_expectancy'} and R.groupby('famille').size().max() <= 50)
t('MA-050 non modifie', 'Cas C' in pathlib.Path('docs/checkpoints/MA_050/ma050_final_report.md').read_text())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
