#!/usr/bin/env python3
"""PROPFIRM-114 phase finale: seconde moitie lue UNE fois, vol
choisie 30% uniquement. Swaps 3/5/7, couts 2bp (+6bp sensibilite),
stabilite MA150/250, references B&H et hasard conditionne."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import charger_D1, sleeve, buyhold, portefeuille, simuler_fenetres, simuler_bootstrap, O
VOL = 0.30
INSTR = {'USTECH': 'USATECHIDXUSD', 'US500': 'USA500IDXUSD', 'DAX': 'DEUIDXEUR'}
DATA = {k: charger_D1(v) for k, v in INSTR.items()}
def moitie2(S):
    return S.iloc[len(S) // 2:].reset_index(drop=True)
def evaluer(S, nom, res):
    H2 = moitie2(S)
    res[nom] = {'n_jours': len(H2), 'debut': H2.date_et.iloc[0], 'fin': H2.date_et.iloc[-1],
                'fenetres_statique': simuler_fenetres(H2.ret.values, H2.ret_low.values, 'statique'),
                'fenetres_trailing': simuler_fenetres(H2.ret.values, H2.ret_low.values, 'trailing'),
                'bootstrap_statique': simuler_bootstrap(H2.ret.values, H2.ret_low.values, 'statique'),
                'bootstrap_trailing': simuler_bootstrap(H2.ret.values, H2.ret_low.values, 'trailing')}
    print(nom, 'P fen stat:', res[nom]['fenetres_statique']['reussite'], 'jour:', res[nom]['fenetres_statique']['echec_jour'],
          '| P fen trail:', res[nom]['fenetres_trailing']['reussite'], '| P boot stat:', res[nom]['bootstrap_statique']['reussite'], flush=True)
res = {'vol_choisie': VOL, 'par_swap': {}}
for swap in (0.03, 0.05, 0.07):
    sleeves = {k: sleeve(D, VOL, 2, swap) for k, D in DATA.items()}
    ports = {**{k: sleeves[k].dropna().reset_index(drop=True) for k in sleeves}, 'EQ3': portefeuille(sleeves)}
    res['par_swap'][str(swap)] = {}
    for nom, S in ports.items(): evaluer(S, nom, res['par_swap'][str(swap)])
# sensibilite couts 6bp (swap 5%)
sleeves6 = {k: sleeve(D, VOL, 6, 0.05) for k, D in DATA.items()}
res['couts_6bp_swap5'] = {}
evaluer(portefeuille(sleeves6), 'EQ3', res['couts_6bp_swap5'])
# stabilite MA150/MA250 (swap 5%, 2bp)
for L in (150, 250):
    sl = {k: sleeve(D, VOL, 2, 0.05, L_ma=L) for k, D in DATA.items()}
    res[f'stabilite_MA{L}'] = {}
    evaluer(portefeuille(sl), 'EQ3', res[f'stabilite_MA{L}'])
# reference buy & hold (swap 5%)
bh = {k: buyhold(D, 0.05) for k, D in DATA.items()}
res['reference_buyhold_swap5'] = {}
for nom, S in {**{k: v.dropna().reset_index(drop=True) for k, v in bh.items()}, 'EQ3': portefeuille(bh)}.items():
    evaluer(S, nom, res['reference_buyhold_swap5'])
# reference hasard: poids de la sleeve EQ3 (vol choisie, swap 5%) permutes par blocs de 10j, par indice
rng = np.random.default_rng(20260901)
res['reference_hasard_swap5'] = {}
sl_r = {}
for k, D in DATA.items():
    base = sleeve(D, VOL, 2, 0.05)
    c = D.c.values.astype(float)
    logr = np.full(len(c), np.nan); logr[1:] = np.log(c[1:] / c[:-1])
    vol20 = (pd.Series(logr).rolling(20).std() * np.sqrt(252)).values
    ma = pd.Series(c).rolling(200).mean().values
    cible = np.where(np.isfinite(ma) & np.isfinite(vol20) & (c > ma), np.minimum(2.0, VOL / np.where(vol20 > 0, vol20, np.nan)), 0.0)
    cible = np.where(np.isfinite(cible), cible, 0.0)
    blocs = [cible[i:i + 10] for i in range(0, len(cible), 10)]
    rng.shuffle(blocs)
    perm = np.concatenate(blocs)[:len(cible)]
    sl_r[k] = sleeve(D, VOL, 2, 0.05, poids_permutes=perm)
evaluer(portefeuille(sl_r), 'EQ3', res['reference_hasard_swap5'])
(O / 'prop_moitie2.json').write_text(json.dumps(res, indent=1, default=str))
print('SECONDE MOITIE LUE UNE FOIS - TERMINE')
