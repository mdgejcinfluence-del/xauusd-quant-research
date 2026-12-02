#!/usr/bin/env python3
"""Tests etapes 2-5."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003'); ok = []
def t(n, c): ok.append((n, bool(c)))
U = pd.read_csv(O / 'discrimination_univariee.csv').set_index('variable')
t('signature excursion: AUC inversee ret_15m > 0,75 oct et nov', (1 - U.loc['ret_15m_s', 'auc_octobre']) > 0.75 and (1 - U.loc['ret_15m_s', 'auc_novembre']) > 0.75)
t('hypothese RSI refutee (couverture 0%)', json.load(open(O / 'etape3_resultats.json'))['classiques']['rsi_oversold_70']['novembre']['seeds_couvertes_pct'] == 0.0)
G = json.load(open(O / 'gestion_apprise_octobre.json'))
t('gestion apprise: espacement ~3,3 USD, plafond 10, edges decroissants', 3.0 < G['espacement_median_usd'] < 3.6 and G['max_positions_octobre'] == 10 and G['edges_sortie_par_profondeur']['1'] > G['edges_sortie_par_profondeur']['4+'])
V = json.load(open(O / 'etape5_validation.json'))
t('validation: robot ouvre beaucoup plus que le trader (sur-declenchement documente)', V['paniers_robot'] > 5 * V['vrais_paniers_novembre'])
t('paniers retrouves > 50% a +-15 min meme sens', V['vrais_retrouves_meme_sens_15min'] > 0.5 * V['vrais_paniers_novembre'])
vals = [s['pnl_par_unite_total'] for s in V['stabilite'].values()]
t('stabilite +-20%: ecart max-min < 15% du profit central du robot', (max(vals) - min(vals)) / V['pnl_par_unite_robot'] < 0.15)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
