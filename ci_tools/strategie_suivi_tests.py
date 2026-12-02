#!/usr/bin/env python3
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/SUIVI'); ok = []
def t(n, c): ok.append((n, bool(c)))
P1 = json.load(open(O / 'point1_contraintes.json'))
t('point1: H4 accord > 0,9 et simultanes max 2', P1['accord_tendance_H4'] > 0.9 and P1['paniers_simultanes_max'] == 2)
t('point1: robot v2 reduit le flot sous 250 paniers (vs 825)', P1['robot_v2']['paniers_robot_novembre'] < 250)
U = pd.read_csv(O / 'point2_discrimination_tick.csv').set_index('variable')
t('point2: mvt 10 min inverse AUC > 0,8 les deux mois', (1-U.loc['mvt_10m_oriente','auc_oct']) > 0.8 and (1-U.loc['mvt_10m_oriente','auc_nov']) > 0.8)
t('point2: niveaux ronds sans effet (AUC 100 dans 0,45-0,60)', 0.45 < U.loc['dist_niveau_100','auc_oct'] < 0.60)
R = pd.read_csv(O / 'point3_toutes_regles.csv')
t('point3: 140 regles scorees, meilleur F1 octobre < 0,10', len(R) == 140 and R.f1_oct.max() < 0.10)
P4 = json.load(open(O / 'point4_synthese.json'))
t('point4: majorite de seeds ratees par union top10', P4['n_ratees_union_top10'] > P4['n_seeds'] / 2)
P5 = json.load(open(O / 'point5_planB.json'))
t('point5: novembre du plan B negatif en USD lot 0,01 (echec documente, pas masque)', P5['novembre']['profit_usd_lot001_total'] < 0)
t('point5: pire flottant novembre rapporte et < -400 USD', P5['novembre']['pire_flottant_usd_lot001'] < -400)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
