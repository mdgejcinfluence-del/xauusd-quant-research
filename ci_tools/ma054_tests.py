#!/usr/bin/env python3
"""MA-054 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_054'); ok = []
def t(n, c): ok.append((n, bool(c)))
R = pd.read_csv(O / 'inventory_backtest_results.csv')
t('univers obligatoires presents (S0 x10, S1, S2, S3, S4, S5)', set(R.univers) >= {'S1_cote_randomise', 'S2_inverse', 'S3_excursions', 'S4_signaux_rejetes', 'S5_session_apparie'} and sum(u.startswith('S0') for u in R.univers.unique()) == 10)
t('baseline no-add P5 comparee partout hors S0', set(R[R.politique == 'P5_no_add'].univers) >= {'S1_cote_randomise', 'S2_inverse', 'S3_excursions', 'S4_signaux_rejetes', 'S5_session_apparie'})
v = R[(R.univers == 'S4_signaux_rejetes') & (R.politique == 'P1_iroharo_like') & (R.periode == 'valid')].iloc[0]
t('S4 (vrais signaux rejetes) negatif en validation sous P1', v.profit_factor < 1.0)
s0 = R[R.univers.str.startswith('S0') & (R.periode == 'valid')]
t('dispersion des seeds aleatoires documentee (le hasard atteint PF>1,3)', s0.profit_factor.max() > 1.3 and s0.profit_factor.min() < 0.7)
eng = open('ci_tools/ma054_inventory_policy_engine.py').read()
t('hard stop obligatoire dans la politique (moteur sans stop invalide)', 'hard_stop' in eng and 'HARD_STOP' in eng)
t('execution bid/ask (entree ask/bid, sortie bid/ask)', 'ask[i]' in eng and 'bid[i]' in eng)
t('aucun broker / trading reel', 'broker' not in eng.lower())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
