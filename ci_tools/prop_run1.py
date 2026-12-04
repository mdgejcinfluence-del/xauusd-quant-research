#!/usr/bin/env python3
"""PROPFIRM-114 moitie 1: choix de la vol cible (swap central 5%,
couts 2bp, DD statique pour le choix). Seconde moitie NON lue."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import charger_D1, sleeve, portefeuille, simuler_fenetres, simuler_bootstrap, O
INSTR = {'USTECH': 'USATECHIDXUSD', 'US500': 'USA500IDXUSD', 'DAX': 'DEUIDXEUR'}
DATA = {k: charger_D1(v) for k, v in INSTR.items()}
for k, D in DATA.items(): print(k, len(D), D.date_et.iloc[0], '->', D.date_et.iloc[-1], flush=True)
# correlations sur closes communs
closes = None
for k, D in DATA.items():
    s = D.set_index('date_et')['c'].rename(k)
    closes = s.to_frame() if closes is None else closes.join(s, how='inner')
R = np.log(closes / closes.shift(1)).dropna()
milieu = len(R) // 2
corr = {'total': R.corr().round(3).to_dict(), 'moitie1': R.iloc[:milieu].corr().round(3).to_dict(), 'moitie2_non_utilisee_pour_choix': 'calculee en phase finale seulement'}
VOLS = [0.10, 0.15, 0.20, 0.25, 0.30]
res = {'correlations_moitie1_et_total': corr, 'portefeuilles': {}}
series_eq = {}
for vol in VOLS:
    sleeves = {k: sleeve(D, vol, 2, 0.05) for k, D in DATA.items()}
    ports = {**{k: sleeves[k].dropna().reset_index(drop=True) for k in sleeves}, 'EQ3': portefeuille(sleeves)}
    for nom, S in ports.items():
        h = len(S) // 2
        H1 = S.iloc[:h]
        entree = {'n_jours_total': len(S), 'frontiere_moitie': S.date_et.iloc[h] if h < len(S) else None,
                  'fenetres_statique': simuler_fenetres(H1.ret.values, H1.ret_low.values, 'statique'),
                  'fenetres_trailing': simuler_fenetres(H1.ret.values, H1.ret_low.values, 'trailing'),
                  'bootstrap_statique': simuler_bootstrap(H1.ret.values, H1.ret_low.values, 'statique'),
                  'bootstrap_trailing': simuler_bootstrap(H1.ret.values, H1.ret_low.values, 'trailing')}
        res['portefeuilles'].setdefault(nom, {})[str(vol)] = entree
        if nom == 'EQ3': series_eq[vol] = entree
        print('vol', vol, nom, 'P fenetres statique:', entree['fenetres_statique']['reussite'], 'echec_jour:', entree['fenetres_statique']['echec_jour'], 'P bootstrap statique:', entree['bootstrap_statique']['reussite'], flush=True)
choix = max(VOLS, key=lambda v: (series_eq[v]['fenetres_statique']['reussite'], -v))
res['vol_choisie_sur_moitie1_EQ3'] = choix
(O / 'prop_moitie1.json').write_text(json.dumps(res, indent=1, default=str))
print('VOL CHOISIE (moitie 1, EQ3, fenetres DD statique):', choix)
print('MOITIE 1 TERMINEE - seconde moitie non lue')
