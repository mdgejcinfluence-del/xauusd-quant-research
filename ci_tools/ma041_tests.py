#!/usr/bin/env python3
"""MA-041 controles: capital suiveur, normalisation, reconciliation."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_041'); ok = []
def t(n, c): ok.append((n, bool(c)))
cap = pd.read_csv(O/'01_CAPITAL_RECONSTRUCTION/capital_timeline.csv')
t('solde final suiveur 17427,31 USC', abs(cap.solde_apres_usc.iloc[-1] - 17427.31) < 0.01)
t('credits IDTR 11150 USC', abs(cap[(cap.nature == 'ecriture_balance') & (cap.montant_usc > 1000)].montant_usc.sum() - 11150) < 0.01)
N = json.loads((O/'03_SOURCE_VS_FOLLOWER/NORMALIZED.json').read_text())
t('normalise T3: esperance par lot superieure a T1', N['T3']['esperance_par_lot_usc'] > N['T1']['esperance_par_lot_usc'])
t('bp par position T4 > T3 > T1 sur la fenetre', N['T4']['esperance_bp_par_position'] > N['T3']['esperance_bp_par_position'] > N['T1']['esperance_bp_par_position'])
reg = pd.read_csv('docs/checkpoints/MA_039/FINANCIAL_REGISTER_REF_C.csv')
t('4045 paniers toujours reconciles', len(reg) == 4045)
import subprocess
t('main inchangee', subprocess.run(['git', 'rev-parse', 'main'], capture_output=True, text=True).stdout.strip() == '98bfd359bac34a0f62ced3eaca9975877a6f235d')
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
