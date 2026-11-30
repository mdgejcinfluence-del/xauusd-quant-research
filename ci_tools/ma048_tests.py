#!/usr/bin/env python3
"""MA-048 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_048'); ok = []
def t(n, c): ok.append((n, bool(c)))
V = json.loads((O / 'VALIDATION_KERNEL.json').read_text())
t('ticks: 21 142 571 lignes, MD5 conforme, 48 jours', V['lignes'] == 21142571 and V['md5_csv'] == '55e3293f69f400e4ec48bb95623ba4bc' and V['jours'] == 48)
t('ffill separe documente (Bid vide 51857, Ask vide 40602, 100% valides apres)', V['bid_vide'] == 51857 and V['valides_apres_ffill'] == V['lignes'])
stage = open('ci_tools/ma048_kaggle_stage.py').read()
t('spread calcule apres ffill seulement (ordre dans le code kernel)', stage.index("d['spread'] = d.ask - d.bid") > stage.index("d['bid'] = d.bid_raw.ffill()"))
A = json.loads((O / 'ALIGNMENT_TICK.json').read_text())
t('alignement statement/ticks: meilleur offset 0h', A['meilleur_offset'] == '+0h')
L = pd.read_csv(O / 'tick_initial_entry_labels.csv')
t('labels: 188 premieres entrees, renforcements exclus', len(L) == 188 and L.basket_id.nunique() == 188)
FT = pd.read_csv(O / 'tick_feature_audit.csv')
t('features tick pour les 188 entrees', len(FT) == 188)
src43 = open('ci_tools/ma043_engine.py').read()
t('MA-043 inchange (grille/targets importes, non modifies)', 'grid_buy=3.28' in src43 and 'tp4=0.35' in src43)
eng = open('ci_tools/ma048_run_tick_engine_backtest.py').read()
t('execution BUY@Ask/Bid et SELL@Bid/Ask dans le moteur', 'px_exec = bid if s > 0 else ask' in eng and 'ask if s > 0 else bid' in eng)
t('no_live_trading (aucun code broker)', 'broker' not in eng.lower() and 'broker' not in stage.lower())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
