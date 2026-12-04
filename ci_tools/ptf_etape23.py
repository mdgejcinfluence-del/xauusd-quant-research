#!/usr/bin/env python3
"""ETAPES 2+3 moitie 1: portefeuilles (i)/(ii), correlations,
choix du levier. Seconde moitie NON lue."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ptf_moteur import charger_marches, prep, sleeve_A, sleeve_B, sleeve_C, simuler_fenetres, simuler_bootstrap, O
M = {k: prep(D) for k, D in charger_marches().items()}
SLEEVES = {}
for nom, D in M.items():
    SLEEVES[(nom, 'A')] = sleeve_A(D, long_short=(nom == 'USDJPY'))
    SLEEVES[(nom, 'B')] = sleeve_B(D)
    SLEEVES[(nom, 'C')] = sleeve_C(D)
dates = sorted(set().union(*[set(S.date_et) for S in SLEEVES.values()]))
def aligne(S, col):
    return S.set_index('date_et')[col].reindex(dates).fillna(0.0).values
RET = {k: aligne(S, 'ret') for k, S in SLEEVES.items()}
LOW = {k: aligne(S, 'ret_low') for k, S in SLEEVES.items()}
W = {k: aligne(S, 'w') for k, S in SLEEVES.items()}
H = len(dates) // 2
cles = list(SLEEVES.keys())
vols1 = {k: float(np.std(RET[k][:H]) * np.sqrt(252)) for k in cles}
poids_bruts = {k: 1.0 / vols1[k] if vols1[k] > 0 else 0.0 for k in cles}
tot1 = {k: float(np.prod(1 + RET[k][:H]) - 1) for k in cles}
positifs = [k for k in cles if tot1[k] > 0]
def construire(selection):
    s = sum(poids_bruts[k] for k in selection)
    p = {k: poids_bruts[k] / s for k in selection}
    ret = sum(p[k] * RET[k] for k in selection); low = sum(p[k] * LOW[k] for k in selection)
    expo = sum(p[k] * np.abs(W[k]) for k in selection)
    npos = sum((W[k] != 0).astype(float) for k in selection)
    return p, ret, low, expo, npos
res = {'frontiere': dates[H], 'vols_moitie1': {f'{k[0]}_{k[1]}': round(v, 4) for k, v in vols1.items()},
       'rendements_moitie1_par_sleeve_pct': {f'{k[0]}_{k[1]}': round(v * 100, 2) for k, v in tot1.items()},
       'positifs_moitie1': [f'{k[0]}_{k[1]}' for k in positifs]}
versions = {}
for nom_ver, sel in (('i_toutes', cles), ('ii_positifs_moitie1', positifs)):
    p, ret, low, expo, npos = construire(sel)
    eq = np.cumprod(1 + ret[:H]); pic = np.maximum.accumulate(eq)
    i_pic = int(np.argmax(eq / pic - 1 if False else (eq - pic)))
    dd_series = eq / pic - 1; i_trough = int(np.argmin(dd_series)); i_peak = int(np.argmax(eq[:i_trough + 1])) if i_trough > 0 else 0
    versions[nom_ver] = {'poids': {f'{k[0]}_{k[1]}': round(float(p[k]), 4) for k in sel},
                         'positions_simultanees_moy': round(float(npos[:H].mean()), 2), 'positions_max': int(npos[:H].max()),
                         'exposition_max': round(float(expo[:H].max()), 3),
                         'pire_jour_cloture_pct_moitie1': round(float(ret[:H].min() * 100), 2),
                         'pire_jour_intra_pct_moitie1': round(float(low[:H].min() * 100), 2),
                         'fenetre_pire_dd_moitie1': [dates[i_peak], dates[i_trough]]}
    res[nom_ver] = versions[nom_ver]
    # choix du levier sur moitie 1
    choix = {}
    for lev in (1.0, 1.5, 2.0, 3.0):
        f = simuler_fenetres(ret[:H] * lev, low[:H] * lev, 'statique', horizon=63)
        choix[str(lev)] = f
        print(nom_ver, 'levier', lev, 'P statique:', f['reussite'], 'jour:', f['echec_jour'], 'dd:', f['echec_dd'], 'delai:', f['delai'], flush=True)
    meilleur = max(choix, key=lambda L: (choix[L]['reussite'], -float(L)))
    res[nom_ver]['leviers_moitie1'] = choix; res[nom_ver]['levier_choisi'] = float(meilleur)
    versions[nom_ver]['ret'] = ret; versions[nom_ver]['low'] = low
# correlations marches
closes = None
for k, D in M.items():
    s = D.set_index('date_et')['c'].rename(k)
    closes = s.to_frame() if closes is None else closes.join(s, how='inner')
R = np.log(closes / closes.shift(1)).dropna()
res['correlations_total'] = R.corr().round(3).to_dict()
Rh = R[R.index <= res['frontiere']]
res['correlations_moitie1'] = Rh.corr().round(3).to_dict()
d0, d1 = versions['i_toutes']['fenetre_pire_dd_moitie1']
Rdd = R[(R.index >= d0) & (R.index <= d1)]
res['correlations_pire_dd_moitie1'] = Rdd.corr().round(3).to_dict() if len(Rdd) > 5 else 'fenetre trop courte'
(O / 'ptf_etape2_moitie1.json').write_text(json.dumps(res, indent=1, default=str))
np.savez(O / 'ptf_series.npz', dates=np.array(dates), **{f'{k[0]}_{k[1]}_ret': RET[k] for k in cles}, **{f'{k[0]}_{k[1]}_low': LOW[k] for k in cles})
print('frontiere moitie:', dates[H], '| positifs moitie1:', res['positifs_moitie1'])
print('ETAPE 2 + CHOIX LEVIER TERMINES (seconde moitie non lue)')
