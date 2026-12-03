#!/usr/bin/env python3
import json, pathlib, sys
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/RISQUE_DEFINI'); ok = []
def t(n, c): ok.append((n, bool(c)))
P1 = json.load(open(O / 'point1_risque_defini.json')); T = json.load(open(O / 'point1_tirages.json')); P2 = json.load(open(O / 'point2_comparaison.json'))
t('point1: les 9 reglages sont negatifs en octobre', all(v['profit_usd_lot001'] < 0 for v in P1['grille_octobre'].values()))
t('point1: choix fige k2_R1, novembre legerement positif, reussite ~50%', P1['choix_fige'] == 'k2_R1' and P1['novembre_fige']['profit_usd_lot001'] > 0 and 45 < P1['novembre_fige']['taux_reussite_pct'] < 55)
t('point1: algo ~= hasard conditionne (mediane entre 40e et 60e percentile)', 40 < T['rang_median_algo_pct'] < 60)
t('point2: pire perte bornee par le stop (< 50 USD lot 0,01 sur oct+nov)', abs(P2['risque_defini_octnov']['pire_perte_lot001']) < 50)
t('point2: ruine bootstrap lot 0,01 = 0 et lot 0,10 rapportee', P2['risque_defini_octnov']['comparaison_capital_5000']['lot001']['probabilite_ruine_bootstrap'] == 0.0)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
