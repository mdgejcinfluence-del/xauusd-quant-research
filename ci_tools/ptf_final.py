#!/usr/bin/env python3
"""Phase finale: seconde moitie lue UNE fois (levier 3x), swaps
3/7, stabilite +-20%, references, arithmetique etape 4."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ptf_moteur import charger_marches, prep, sleeve_A, sleeve_B, sleeve_C, simuler_fenetres, simuler_bootstrap, O
LEV = 3.0
M = {k: prep(D) for k, D in charger_marches().items()}
def construire_sleeves(swap, variantes=None):
    S = {}
    for nom, D in M.items():
        ls = (nom == 'USDJPY')
        if variantes == 'A160': S[(nom, 'A')] = sleeve_A(D, swap=swap, ma='ma160', long_short=ls)
        elif variantes == 'A240': S[(nom, 'A')] = sleeve_A(D, swap=swap, ma='ma240', long_short=ls)
        else: S[(nom, 'A')] = sleeve_A(D, swap=swap, long_short=ls)
        if variantes == 'Bbas': S[(nom, 'B')] = sleeve_B(D, swap=swap, entree=44, sortie=16, k_stop=1.6)
        elif variantes == 'Bhaut': S[(nom, 'B')] = sleeve_B(D, swap=swap, entree=66, sortie=24, k_stop=2.4)
        else: S[(nom, 'B')] = sleeve_B(D, swap=swap)
        if variantes == 'Cbas': S[(nom, 'C')] = sleeve_C(D, swap=swap, ma_c='ma40', ma_l='ma160')
        elif variantes == 'Chaut': S[(nom, 'C')] = sleeve_C(D, swap=swap, ma_c='ma60', ma_l='ma240')
        else: S[(nom, 'C')] = sleeve_C(D, swap=swap)
    return S
def aligner(SLEEVES):
    dates = sorted(set().union(*[set(S.date_et) for S in SLEEVES.values()]))
    RET = {k: S.set_index('date_et')['ret'].reindex(dates).fillna(0.0).values for k, S in SLEEVES.items()}
    LOW = {k: S.set_index('date_et')['ret_low'].reindex(dates).fillna(0.0).values for k, S in SLEEVES.items()}
    return dates, RET, LOW
def poids_et_selection(dates, RET):
    H = len(dates) // 2
    vols = {k: float(np.std(RET[k][:H]) * np.sqrt(252)) for k in RET}
    pb = {k: 1.0 / vols[k] if vols[k] > 0 else 0.0 for k in RET}
    tot = {k: float(np.prod(1 + RET[k][:H]) - 1) for k in RET}
    return H, pb, [k for k in RET if tot[k] > 0]
def portefeuille(dates, RET, LOW, pb, sel):
    s = sum(pb[k] for k in sel); p = {k: pb[k] / s for k in sel}
    return sum(p[k] * RET[k] for k in sel), sum(p[k] * LOW[k] for k in sel)
def evaluer(ret, low, nom, res):
    H = len(ret) // 2; r2, l2 = ret[H:] * LEV, low[H:] * LEV
    res[nom] = {'fenetres_statique': simuler_fenetres(r2, l2, 'statique', horizon=63),
                'fenetres_trailing': simuler_fenetres(r2, l2, 'trailing', horizon=63),
                'bootstrap_statique': simuler_bootstrap(r2, l2, 'statique', horizon=63)}
    print(nom, 'P stat:', res[nom]['fenetres_statique']['reussite'], 'jour:', res[nom]['fenetres_statique']['echec_jour'],
          'dd:', res[nom]['fenetres_statique']['echec_dd'], 'delai:', res[nom]['fenetres_statique']['delai'],
          '| trail:', res[nom]['fenetres_trailing']['reussite'], '| boot:', res[nom]['bootstrap_statique']['reussite'], flush=True)
res = {'levier': LEV}
S5 = construire_sleeves(0.05)
dates, RET, LOW = aligner(S5)
H, pb, positifs = poids_et_selection(dates, RET)
res['positifs_moitie1'] = [f'{k[0]}_{k[1]}' for k in positifs]
print('positifs (recalcule, doit etre USTECH_A/US500_A):', res['positifs_moitie1'])
for nom_ver, sel in (('i_toutes', list(RET.keys())), ('ii_positifs', positifs)):
    ret, low = portefeuille(dates, RET, LOW, pb, sel)
    evaluer(ret, low, f'principal_swap5_{nom_ver}', res)
    # etape 4 arithmetique (historique complet, levier 1, descriptif)
    eq = np.cumprod(1 + ret); ans = len(ret) / 252
    res[f'arithmetique_{nom_ver}'] = {'rendement_annuel_pct': round(float(eq[-1] ** (1 / ans) - 1) * 100, 2),
        'vol_pct': round(float(np.std(ret) * np.sqrt(252) * 100), 2),
        'sharpe': round(float(np.mean(ret) / np.std(ret) * np.sqrt(252)), 3) if np.std(ret) > 0 else None,
        'rendement_total_pct': round(float(eq[-1] - 1) * 100, 1), 'dd_max_pct': round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 2)}
    vol_lev = res[f'arithmetique_{nom_ver}']['vol_pct'] * LEV
    res[f'arithmetique_{nom_ver}']['sharpe_requis_pour_+15%_en_63j'] = round(0.60 / (vol_lev / 100), 2)
    res[f'arithmetique_{nom_ver}']['vol_au_levier_pct'] = round(vol_lev, 1)
for swap in (0.03, 0.07):
    Sx = construire_sleeves(swap)
    dx, RTx, LWx = aligner(Sx)
    ret, low = portefeuille(dx, RTx, LWx, pb, positifs)
    evaluer(ret, low, f'swap{int(swap*100)}_ii', res)
for var in ('A160', 'A240', 'Cbas', 'Chaut', 'Bbas', 'Bhaut'):
    Sv = construire_sleeves(0.05, variantes=var)
    dv, RTv, LWv = aligner(Sv)
    Hv, pbv, _ = poids_et_selection(dv, RTv)
    ret, low = portefeuille(dv, RTv, LWv, pbv, list(RTv.keys()))
    evaluer(ret, low, f'stabilite_{var}_i', res)
# buy & hold poids egaux marches (seconde moitie, levier 3)
bh = {}
for nom, D in M.items():
    c = D.c.values.astype(float); l = D.l.values.astype(float)
    r = np.full(len(c), np.nan); lw = np.full(len(c), np.nan)
    r[1:] = c[1:] / c[:-1] - 1 - 0.05 / 252; lw[1:] = l[1:] / c[:-1] - 1 - 0.05 / 252
    bh[nom] = pd.DataFrame({'date_et': D.date_et, 'ret': r, 'ret_low': lw, 'w': 1.0})
db, RTb, LWb = aligner(bh)
ret_bh = sum(RTb[k] for k in RTb) / len(RTb); low_bh = sum(LWb[k] for k in LWb) / len(LWb)
evaluer(ret_bh, low_bh, 'reference_buyhold', res)
# hasard: poids des sleeves (ii) permutes par blocs de 10 j
rng = np.random.default_rng(20260901)
RETr = {}
for k in positifs:
    S = S5[k]; w = S.set_index('date_et')['w'].reindex(dates).fillna(0.0).values
    blocs = [w[i:i + 10] for i in range(0, len(w), 10)]; rng.shuffle(blocs); wp = np.concatenate(blocs)[:len(w)]
    D = M[k[0]]; c = D.c.values.astype(float); l = D.l.values.astype(float); h = D.h.values.astype(float)
    idx = {d: i for i, d in enumerate(D.date_et)}
    ret = np.zeros(len(dates)); low = np.zeros(len(dates))
    for j, d in enumerate(dates):
        if d in idx and idx[d] > 0:
            i = idx[d]; adv = l[i] if wp[j] >= 0 else h[i]
            ret[j] = wp[j] * (c[i] / c[i - 1] - 1) - abs(wp[j]) * 0.05 / 252
            low[j] = wp[j] * (adv / c[i - 1] - 1) - abs(wp[j]) * 0.05 / 252
    RETr[k] = ret
    if k == positifs[0]: LOWr = {k: low}
    else: LOWr[k] = low
ret_r, low_r = portefeuille(dates, RETr, LOWr, pb, positifs)
evaluer(ret_r, low_r, 'reference_hasard_ii', res)
(O / 'ptf_resultats_finaux.json').write_text(json.dumps(res, indent=1, default=str))
print('SECONDE MOITIE LUE UNE FOIS - TERMINE')
