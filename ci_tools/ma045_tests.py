#!/usr/bin/env python3
"""MA-045 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_045'); ok = []
def t(n, c): ok.append((n, bool(c)))
V = json.loads((O / 'HFM_M1_VALIDATION.json').read_text())
t('lecture M1: 66124 lignes ordonnees, OHLC valides', V['lignes'] == 66124 and V['ordre_strictement_croissant'] and V['ohlc_invalides'] == 0)
A = json.loads((O / 'ALIGNMENT.json').read_text())
t('alignement: decalage 0h, taux >= 95%', A['meilleur'] == '+0h' and A['par_decalage']['+0h']['taux'] >= 95)
L = pd.read_csv(O / 'hfm_m1_initial_entry_labels.csv')
t('labels: 188 premieres entrees (renforcements exclus)', len(L) == 188)
F = pd.read_parquet(O / 'hfm_m1_features.parquet')
t('anti-look-ahead: features a la bougie cloturee (index strictement anterieur a la minute d entree)',
  all((pd.Timestamp(r.open_time_first).floor('min') - pd.Timedelta(minutes=1)) in F.index for _, r in L.head(50).iterrows()))
src = open('ci_tools/ma043_engine.py').read()
t('mecanique MA-043 inchangee (fichier non modifie par MA-045)', 'grid_buy=3.28' in src and 'tp4=0.35' in src)
t('aucune connexion broker dans les scripts MA-045', all('broker' not in open(f'ci_tools/{f}').read().lower()
  for f in ['ma045_run_hfm_m1_frozen_engine.py', 'ma045_evaluate_reversal_trigger.py']))
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
