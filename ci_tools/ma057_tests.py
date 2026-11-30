#!/usr/bin/env python3
"""MA-057 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_057'); ok = []
def t(n, c): ok.append((n, bool(c)))
A = pd.read_csv(O / 'post_signal_path_atlas.csv')
t('atlas: 2 familles x 2 periodes x 3 horizons', len(A) == 12)
L = pd.read_csv(O / 'limit_entry_results.csv')
v = L[(L.construction == 'immediat_0.0') & (L.periode == 'valid')]
t('immediat negatif en validation sur S1 et C1', (v.expectancy_par_signal < 0).all())
t('toutes les limites restent negatives (par signal)', (L.expectancy_par_signal < 0).all())
T = pd.read_csv(O / 'timing_confirmation_results.csv'); R = pd.read_csv(O / 'retest_entry_results.csv')
t('delais/confirmation/retest tous negatifs', (T.expectancy_par_signal < 0).all() and (R.expectancy_par_signal < 0).all())
RS = pd.read_csv(O / 'rescue_results.csv')
sr = RS[RS.variante == 'avec_rescue']; ss = RS[RS.variante == 'sans_rescue']
t('rescue: win rate en hausse mais pire trade aggrave (convexite)', float(sr.win_rate_pct.mean()) > float(ss.win_rate_pct.mean()) and float(sr.pire_trade.min()) < float(ss.pire_trade.min()))
N = pd.read_csv(O / 'no_trade_filter_results.csv')
t('filtres no-trade ne battent pas random de facon utile (tous negatifs)', (N[N.filtre != 'random_meme_freq'].expectancy < 0).all())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
