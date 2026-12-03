#!/usr/bin/env python3
import json, pathlib, sys
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/ALGO_V1'); ok = []
def t(n, c): ok.append((n, bool(c)))
P1 = json.load(open(O / 'point1_algo_v1.json')); P2 = json.load(open(O / 'point2_protections.json')); P3 = json.load(open(O / 'point3_pire_cas.json'))
t('point1: X choisi = 4 (meilleur octobre) et novembre positif mais pire panier < -600', P1['X_choisi_octobre'] == 4 and P1['novembre_fige']['profit_usd_lot001'] > 0 and P1['novembre_fige']['pire_panier_lot001'] < -600)
t('point2: coupe -10% borne le flottant (~-12%) mais profit net negatif', P2['b_coupe_moins10pct_capital']['pire_flottant_pct_capital'] > -15 and P2['b_coupe_moins10pct_capital']['profit_net_usd'] < 0)
t('point2: plafond seul laisse un flottant < -100% du capital', P2['a_plafond6_seul']['pire_flottant_pct_capital'] < -100)
t('point2: probabilites de ruine rapportees pour les 3 variantes', all('probabilite_ruine_bootstrap' in P2[k] for k in ('a_plafond6_seul', 'b_coupe_moins10pct_capital', 'c_lot_reduit')))
t('point3: -100 USD sans retour = -852 par unite, lot 0,19 > 16 000 USD', P3['mouvement_adverse_100usd_sans_retour']['perte_par_unite_001'] < -850 and P3['mouvement_adverse_100usd_sans_retour']['par_lot']['lot_0.19']['perte_flottante_usd'] > 16000)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
