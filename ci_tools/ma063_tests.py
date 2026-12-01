#!/usr/bin/env python3
"""MA-063 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_063'); ok = []
def t(n, c): ok.append((n, bool(c)))
A = pd.read_csv(O / 'adaptive_management_results.csv').set_index('politique')
t('E combinee > A reference et > random (expectancy totale test)', A.loc['E_combinee', 'expectancy_totale'] > A.loc['A_reference', 'expectancy_totale'] > A.loc['random_refus', 'expectancy_totale'])
t('B protege degrade (hard stop serre = plus de stops)', A.loc['B_protege', 'hard_stop_pct'] > A.loc['A_reference', 'hard_stop_pct'])
S = pd.read_csv(O / 't1_counterfactual_summary.csv').set_index('variante')
t('T1: hard stop 50 supprime la catastrophe sur les 188 paniers (in-sample)', S.loc['hard_stop_50', 'pire'] > 0 and S.loc['reference_MA058', 'pire'] < -35)
t('reference MA-058 reproduite a l identique (+286,19)', abs(S.loc['reference_MA058', 'somme_par_unite'] - 286.193) < 0.01)
U = pd.read_csv(O / 'signal_universe_audit.csv')
t('audit familles en PnL total (denominateurs separes)', set(U.columns) >= {'expectancy_par_candidat', 'pnl_total'} and 'par_unite' not in ' '.join(U.columns))
Q = pd.read_csv(O / 'quality_recommendations_test.csv').set_index('recommandation')
t('score qualite: ACCEPT positif, REJECT negatif sur test', Q.loc['ACCEPT', 'expectancy_totale'] > 0 > Q.loc['REJECT', 'expectancy_totale'])
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
