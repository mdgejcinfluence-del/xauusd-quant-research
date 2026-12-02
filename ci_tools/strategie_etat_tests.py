#!/usr/bin/env python3
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/SUIVI'); ok = []
def t(n, c): ok.append((n, bool(c)))
P1 = json.load(open(O / 'point1_etat_reel.json'))
t('point1: etat reel ne date pas mieux (precision nov < 5%, rappel < 15%)', P1['nov']['precision_2min'] < 0.05 and P1['nov']['rappel_2min'] < 0.15)
t('point1: regle multiplie le taux de base par > 5', P1['nov']['taux_si_regle'] > 5 * P1['nov']['taux_base_par_minute'])
P3 = json.load(open(O / 'point3_declencheurs_compte.json'))
t('point3: seeds apres gains (75% > minutes 48%) et aucun panier ouvert a 96%', P3['part_seeds_pnl_jour_positif'] > 0.7 and P3['toutes_seeds']['part_panier_deja_ouvert'] < 0.05)
P4 = json.load(open(O / 'point4_hasard.json'))
t('point4: mediane seeds ~= mediane tirages (ecart < 0,2 USD/unite)', abs(P4['seeds_pnl_par_unite_median'] - P4['tirages_pnl_par_unite_median']) < 0.2)
t('point4: 1000 tirages, mecanique gagnante aussi au hasard (>80%)', P4['n_tirages'] == 1000 and P4['tirages_pct_gagnants'] > 0.8)
P5 = json.load(open(O / 'point5_protection.json'))
t('point5: pire flottant reel des paniers longs < -2000 USD documente', min(l['pire_flottant_reel_usd'] for l in P5['paniers_longs_tests']) < -2000)
t('point5: table 10 pos -50 USD au lot 0,19 < -6000 USD', P5['table_flottant_theorique']['10pos_-50usd']['lot_copieur_019'] < -6000)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
