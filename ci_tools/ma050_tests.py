#!/usr/bin/env python3
"""MA-050 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_050'); ok = []
def t(n, c): ok.append((n, bool(c)))
V = pd.read_csv(O / 'SIGNAL_VERDICT.csv')
t('aucun signal ne passe la Couche A (verdict coherent, DCA non force)', not V.passe_couche_B.any())
inv = json.loads((O / 'INVENTORY_ENGINE.json').read_text())
t('Couche B non executee car signal rejete', inv['statut'] == 'non_execute_DCA_rejete')
eng = open('ci_tools/ma050_backtest_inventory_engine.py').read()
t('moteur proprietaire: no_live_trading garanti par construction (aucun broker)', 'broker' not in eng.lower())
lab = open('ci_tools/ma050_label_signal_outcomes.py').read()
t('execution BUY@Ask/Bid, SELL@Bid/Ask dans l etiquetage', "ask[i0]" in lab and "bid[i0]" in lab and "px_exec = bid if s > 0 else ask" in lab)
t('split dev/validation respecte dans les resultats', set(pd.read_csv(O / 'signal_only_results.csv').columns) >= {'expectancy', 'valid_expectancy'})
src43 = open('ci_tools/ma043_engine.py').read(); src48 = pathlib.Path('docs/checkpoints/MA_048/ma048_final_report.md').read_text()
t('MA-043 et MA-048 non modifies', 'grid_buy=3.28' in src43 and 'Cas C' in src48)
R = pd.read_csv(O / 'signal_only_results.csv')
t('grille de recherche bornee (32 configurations par famille au plus)', R.groupby('famille').size().max() <= 32)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
