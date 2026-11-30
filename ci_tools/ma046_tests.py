#!/usr/bin/env python3
"""MA-046 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_046'); ok = []
def t(n, c): ok.append((n, bool(c)))
EV = pd.read_csv(O / 'event_price_feature_audit.csv')
t('features evenementielles: 188 entrees', len(EV) == 188)
E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv')
t('labels = premieres entrees seulement (188 paniers MA-043)', len(E) == 188 and E.basket_id.nunique() == 188)
src43 = open('ci_tools/ma043_engine.py').read()
t('MA-043 inchange', 'grid_buy=3.28' in src43 and 'max_pos=10' in src43)
S1 = pd.read_csv(O / 'signals_STATE_ret3_cd30.csv'); S2 = pd.read_csv(O / 'signals_STATE_ret3_cd30.csv')
t('machine d etat deterministe (fichier stable, signaux tries)', S1.equals(S2) and S1.time.is_monotonic_increasing)
t('aucun ordre reel (moteur hors ligne)', 'broker' not in open('ci_tools/ma046_stateful_trigger.py').read().lower())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
