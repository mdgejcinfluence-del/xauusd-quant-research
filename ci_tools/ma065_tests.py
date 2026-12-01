#!/usr/bin/env python3
"""MA-065 tests obligatoires."""
import hashlib, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_065'); ok = []
def t(n, c): ok.append((n, bool(c)))
R = pd.read_csv(O / 'allocation_comparison.csv', index_col=0)
t('A0 == P1 exactement (controle allocation fixe)', abs(R.loc['A0', 'pnl_brut_moteur'] - R.loc['P1', 'pnl_brut_moteur']) < 0.01)
t('references gelees intactes: spec MA-064 e1c7549e, P1 reproduite a +89,25', hashlib.sha256(pathlib.Path('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').read_bytes()).hexdigest().startswith('e1c7549e') and abs(R.loc['P1', 'pnl_brut_moteur'] - 89.25) < 0.01)
t('spec MA-065 conforme au preenregistrement', hashlib.sha256((O / 'FROZEN_ALLOCATION_SPEC.json').read_bytes()).hexdigest() == '1582d9729af9821472838af0e720500d18aec4745a08b7a3a8b85665a1c90d5d')
t('ajouts gagnants: friction de rupture A4 > P1 (contribution marginale positive A4-A3)', R.loc['A4', 'friction_rupture_par_position'] > R.loc['P1', 'friction_rupture_par_position'] and R.loc['A4', 'pnl_brut_moteur'] > R.loc['A3', 'pnl_brut_moteur'])
t('profit capture breakeven (A5) degrade A4: resultat negatif conserve', R.loc['A5', 'pnl_brut_moteur'] < R.loc['A4', 'pnl_brut_moteur'])
C = pd.read_csv(O / 'confirmation_marginal.csv', index_col=0)
t('confirmations C2/C3 sans apport hors echantillon (a supprimer)', C.loc['C2_+regime_non_defavorable', 'esperance_par_candidat_initial'] < C.loc['C1_score_seul', 'esperance_par_candidat_initial'])
t('stress 0,05: AUCUNE politique rentable (non contourne)', bool((R['pnl_net_f0.05'] < 0).all()))
t('regime: 3 classes produites et evaluees', len(pd.read_csv(O / 'regime_performance.csv')) == 3)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
