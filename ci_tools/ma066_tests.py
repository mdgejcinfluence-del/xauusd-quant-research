#!/usr/bin/env python3
"""MA-066 tests obligatoires."""
import hashlib, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_066'); ok = []
def t(n, c): ok.append((n, bool(c)))
R = pd.read_csv(O / 'cost_comparison.csv', index_col=0)
t('P1 gelee reproduite (+89,25)', abs(R.loc['P1', 'pnl_brut_moteur'] - 89.25) < 0.01)
t('A4 gelee reproduite (+179,41, 799 ajouts)', abs(R.loc['A4', 'pnl_brut_moteur'] - 179.41) < 0.01 and R.loc['A4', 'ajouts_gagnants'] == 799)
t('specs gelees intactes (MA-064 e1c7549e, MA-065 1582d972)', hashlib.sha256(pathlib.Path('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').read_bytes()).hexdigest().startswith('e1c7549e') and hashlib.sha256(pathlib.Path('docs/checkpoints/MA_065/FROZEN_ALLOCATION_SPEC.json').read_bytes()).hexdigest().startswith('1582d972'))
t('spec MA-066 conforme (170dd6ed)', hashlib.sha256((O / 'FROZEN_COST_SPEC.json').read_bytes()).hexdigest() == '170dd6ed4bb5d7dfe21e40a8ad371e1fa4046b34987e92ce8e570c182e96b570')
t('budget friction: rupture A5 > A4 (le moteur reduit la ou la classe n absorbe pas)', R.loc['A5', 'friction_rupture'] > R.loc['A4', 'friction_rupture'])
t('renforcements conditionnels: A6 > A5 en PnL, ajouts comptes', R.loc['A6', 'pnl_brut_moteur'] > R.loc['A5', 'pnl_brut_moteur'] and R.loc['A6', 'ajouts_gagnants'] > 0)
t('capture partielle A7 degrade A6 (negatif conserve, 2e variante refutee)', R.loc['A7', 'pnl_brut_moteur'] < R.loc['A6', 'pnl_brut_moteur'] and R.loc['A7', 'captures_partielles'] > 0)
t('stress 0,05: aucune politique rentable; 0,02: aucune rentable', bool((R['pnl_net_f0.05'] < 0).all()) and bool((R['pnl_net_f0.02'] < 0).all()))
t('table dev produite (2 classes, modes ancres)', len(pd.read_csv(O / 'dev_friction_table.csv')) == 2)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
