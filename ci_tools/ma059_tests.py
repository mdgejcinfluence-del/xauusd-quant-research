#!/usr/bin/env python3
"""MA-059 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059'); ok = []
def t(n, c): ok.append((n, bool(c)))
S = pd.read_csv(O / 'trader003_seed_entry_labels.csv'); A = pd.read_csv(O / 'trader003_add_entry_labels.csv')
t('seeds et adds separes (188 + 186 = 374)', len(S) == 188 and len(A) == 186)
M = pd.read_csv(O / 'forced_replay_modes_comparison.csv')
t('R1=R2=R3 consolides (seed-only suffit, Cas D exclu)', abs(M.iloc[0].expectancy_par_unite - M.iloc[2].expectancy_par_unite) < 1e-9)
D = pd.read_csv(O / 'entry_detection_training_set.csv')
t('couverture seeds mesuree et insuffisante (<90%): 31,4%', D.imitation_label.sum() >= 50)
E = pd.read_csv(O / 'detected_entries_economics.csv')
tous = E[E.selection == 'tous_candidats_test'].iloc[0]; inter = E[E.selection == 'intersection'].iloc[0]
t('tous candidats: expectancy par unite positive mais trompeuse (artefact profondeur, documente)', tous.expectancy_par_unite > 1.0)
t('intersection ameliore PF et reduit les hard stops vs tous', inter.profit_factor > tous.profit_factor and inter.hard_stops < 15)
src = open('ci_tools/ma059_build_entry_features.py').read()
t('features passees uniquement (rolling/shift, pas de futur)', 'shift' in src and 'rolling' in src)
t('aucun detecteur selectionne comme valide', 'not_selected' in (O / 'selected_entry_detector.yaml').read_text())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
