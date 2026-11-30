#!/usr/bin/env python3
"""MA-058 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058'); ok = []
def t(n, c): ok.append((n, bool(c)))
N = pd.read_csv(O / 'trader003_entries_normalized.csv')
t('374 positions normalisees, compte copieur marque', len(N) == 374 and N.is_copy_account.all() and not N.is_master_account.any())
A = pd.read_csv(O / 'trader003_market_alignment.csv')
t('alignement: >= 370 positions verifiables', (A.alignment_status.isin(['ALIGNEE', 'APPROXIMATIVE'])).sum() >= 370)
src = open('ci_tools/ma058_forced_entry_replay.py').read()
t('replay aveugle: aucun acces close/profit dans le moteur', 'close_time' not in src and 'close_price' not in src and 'profit' not in src.split('def rejouer')[1].split('def main')[0])
R = pd.read_csv(O / 'forced_entry_replay_results.csv')
t('188 paniers x 2 moteurs rejoues', len(R) == 376)
C = pd.read_csv(O / 'trader003_vs_engine_comparison.csv')
t('signe trader coherent (expectancy par unite positive, statement +7 323)', C.trader_pnl_par_unite.mean() > 1.5)
m1 = C.M1_iroharo_like_pnl_par_unite; m0 = C.M0_no_management_pnl_par_unite
t('M1 >> M0 a entrees imposees (la valeur est dans les ajouts)', m1.mean() > 1.0 and m0.mean() < 0.3)
t('queue moteur documentee (pire panier M1 < -30)', m1.min() < -30)
t('config hashee', R.config_hash.nunique() == 1)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
