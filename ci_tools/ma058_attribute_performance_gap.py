#!/usr/bin/env python3
"""MA-058 etape 6: attribution post-hoc des ecarts (diagnostic
seulement). Regles simples et documentees a partir des temps de
sortie, motifs et profondeurs deja produits."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058')
C = pd.read_csv(O / 'trader003_vs_engine_comparison.csv', parse_dates=['entry_time', 'trader_exit_time', 'M0_no_management_exit_time', 'M1_iroharo_like_exit_time'])
def attribuer(r, m):
    e, t = r[m + '_pnl_par_unite'], r.trader_pnl_par_unite
    if pd.isna(e): return 'data_alignment_issue'
    if r[m + '_motif'] == 'HARD_STOP': return 'engine_stop_too_tight' if t > 0 else 'engine_tolerated_too_much_drawdown'
    if r[m + '_exit_time'] < r.trader_exit_time and e < t: return 'engine_exit_too_early'
    if r[m + '_exit_time'] > r.trader_exit_time and e < t: return 'engine_exit_too_late'
    if r[m + '_profondeur'] > r.trader_n_positions and e < t: return 'engine_added_too_much'
    if r[m + '_profondeur'] < r.trader_n_positions and e < t: return 'engine_failed_to_add'
    if e >= t: return 'engine_at_least_as_good'
    return 'cost_or_path_difference'
for m in ('M0_no_management', 'M1_iroharo_like'):
    C[m + '_attribution'] = [attribuer(r, m) for _, r in C.iterrows()]
C.to_csv(O / 'performance_gap_attribution.csv', index=False)
for m in ('M0_no_management', 'M1_iroharo_like'):
    print(m, C[m + '_attribution'].value_counts().to_dict())
