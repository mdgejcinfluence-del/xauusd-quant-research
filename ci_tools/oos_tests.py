#!/usr/bin/env python3
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/HORS_ECHANTILLON'); ok = []
def t(n, c): ok.append((n, bool(c)))
S = json.load(open(O / 'synthese.json'))
t('grid: pire flottant <= -2 500 USD (critere danger franchi)', S['grid_total']['pire_flottant'] <= -2500)
t('grid: pire panier <= -500 USD (critere danger franchi)', S['grid_total']['pire_panier'] <= -500)
t('hasard grid: mediane algo < p75 des tirages (avantage non demontre)', S['hasard']['grid_percentile_mediane_algo'] < 75)
t('hasard grid: moyenne algo inferieure aux tirages', S['hasard']['grid_moyenne_algo'] < S['hasard']['grid_moyenne_tirages'])
t('risque defini: profit total negatif sur 8 mois', S['rd_total']['profit'] < 0)
t('par mois: 8 mois presents, janvier conforme au manifeste', len(S['par_mois']) == 8 and S['par_mois'][0]['secondes_ok'])
G = pd.read_csv(O / 'grid_janv_aout_tout.csv'); longs = G[G.duree_min > 360]
t('paniers simules longs: au moins 20 perdants documentes', (longs.pnl_usd_lot001 < 0).sum() >= 20)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
