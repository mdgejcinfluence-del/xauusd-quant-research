#!/usr/bin/env python3
"""MA-059: consolidation R1/R2/R3. L'audit etablit que MA-058
etait deja seed-only avec politique d'ajout moteur active et
journalisee: les trois modes sont le meme replay, chiffres
MA-058 repris tels quels (aucun nouveau calcul deguise)."""
import pathlib
import pandas as pd
O58 = pathlib.Path('docs/checkpoints/MA_058'); O = pathlib.Path('docs/checkpoints/MA_059')
C = pd.read_csv(O58 / 'trader003_vs_engine_comparison.csv')
def stats(col):
    e = C[col]; return {'paniers': len(e), 'expectancy_par_unite': round(e.mean(), 3),
                        'somme_par_unite': round(e.sum(), 2), 'win_rate_pct': round((e > 0).mean() * 100, 1)}
R = pd.DataFrame([
    {'mode': 'R1_MA058_exact', 'definition': 'premieres entrees de panier + ajouts moteur M1 (tel que publie)', **stats('M1_iroharo_like_pnl_par_unite')},
    {'mode': 'R2_seed_only', 'definition': 'identique a R1 par construction (audit): aucun renforcement trader injecte', **stats('M1_iroharo_like_pnl_par_unite')},
    {'mode': 'R3_seed_plus_politique_MA043', 'definition': 'identique a R1: politique d ajout MA-043 deja active et journalisee (decision_log MA-058)', **stats('M1_iroharo_like_pnl_par_unite')},
    {'mode': 'M0_sans_ajout (contraste)', 'definition': 'seed seul, aucun ajout moteur: montre ce que les ajouts apportent', **stats('M0_no_management_pnl_par_unite')},
    {'mode': 'TRADER_003 (reference descriptive)', 'definition': 'sorties historiques, post-hoc uniquement', **stats('trader_pnl_par_unite')}])
R.to_csv(O / 'forced_replay_modes_comparison.csv', index=False); print(R.to_string())
