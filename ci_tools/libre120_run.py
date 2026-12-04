#!/usr/bin/env python3
"""LIBRE-119: A+B, choix du levier moitie 1, evaluation unique
moitie 2. Aucun parametre nouveau."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ab_moteur import charger, prep_B, trades_B, appliquer_plafond, O
from prop_moteur import sleeve as sleeve_A_prop, simuler_fenetres, simuler_bootstrap
DATA = {k: prep_B(D) for k, D in charger().items()}
dates = sorted(set().union(*[set(D.date_et) for D in DATA.values()]))
def aligne(S, col='ret'):
    return S.set_index('date_et')[col].reindex(dates).fillna(0.0).values
A_port = np.mean([aligne(sleeve_A_prop(D, 0.15, 4, 0.05)) for D in DATA.values()], axis=0)
T = pd.DataFrame(appliquer_plafond({k: trades_B(D) for k, D in DATA.items()}))
B_daily = np.zeros(len(dates)); B_low = np.zeros(len(dates)); pos = {d: i for i, d in enumerate(dates)}
for tr in T.itertuples():
    D = DATA[tr.indice]; e, x = int(tr.idx_entree), int(tr.idx_sortie)
    w = 0.005 / (tr.dist / tr.entree)
    c = D.c.values.astype(float); l = D.l.values.astype(float)
    for d in range(e, x + 1):
        j = pos[D.date_et.iloc[d]]
        B_low[j] += w * (l[d] / c[d - 1] - 1) - w * 0.05 / 252
        if d < x: B_daily[j] += w * (c[d] / c[d - 1] - 1) - w * 0.05 / 252
        else: B_daily[j] += w * (tr.sortie / c[d - 1] - 1)
        if d == e: B_daily[j] -= 4 / 10000 * w; B_low[j] -= 4 / 10000 * w
        if d == x: B_daily[j] -= 4 / 10000 * w; B_low[j] -= 4 / 10000 * w
A_low = np.mean([aligne(sleeve_A_prop(D, 0.15, 4, 0.05), 'ret_low') for D in DATA.values()], axis=0)
AB = A_port + B_daily; AB_low = A_low + B_low
H = len(dates) // 2
print('frontiere:', dates[H], '| trades B:', len(T))
choix = {}
for lev in (1.0, 1.5, 2.0, 2.5, 3.0):
    f = simuler_fenetres(AB[:H] * lev, AB_low[:H] * lev, 'statique', horizon=126)
    choix[lev] = f
    print('moitie1 levier', lev, 'P:', f['reussite'], 'jour:', f['echec_jour'], 'dd:', f['echec_dd'], 'delai:', f['delai'], flush=True)
LEV = max(choix, key=lambda L: (choix[L]['reussite'], -L))
print('LEVIER CHOISI:', LEV)
res = {'levier_choisi': LEV, 'choix_moitie1': {str(k): v for k, v in choix.items()}, 'frontiere': dates[H]}
r2, l2 = AB[H:] * LEV, AB_low[H:] * LEV
res['moitie2_statique'] = simuler_fenetres(r2, l2, 'statique', horizon=126)
res['moitie2_trailing'] = simuler_fenetres(r2, l2, 'trailing', horizon=126)
res['moitie2_bootstrap'] = simuler_bootstrap(r2, l2, 'statique', horizon=126)
print('MOITIE 2 statique:', res['moitie2_statique'])
print('MOITIE 2 trailing:', res['moitie2_trailing'])
print('MOITIE 2 bootstrap:', res['moitie2_bootstrap'])
# references meme simulateur, meme levier, moitie 2
bh_r, bh_l = [], []
for k, D in DATA.items():
    c = D.c.values.astype(float); l = D.l.values.astype(float)
    r = np.full(len(c), 0.0); lw = np.full(len(c), 0.0)
    r[1:] = c[1:] / c[:-1] - 1 - 0.05 / 252; lw[1:] = l[1:] / c[:-1] - 1 - 0.05 / 252
    bh_r.append(pd.Series(r, index=D.date_et).reindex(dates).fillna(0.0).values)
    bh_l.append(pd.Series(lw, index=D.date_et).reindex(dates).fillna(0.0).values)
res['ref_buyhold'] = simuler_fenetres(np.mean(bh_r, axis=0)[H:] * LEV, np.mean(bh_l, axis=0)[H:] * LEV, 'statique', horizon=126)
print('ref B&H:', res['ref_buyhold'])
p = res['moitie2_statique']['reussite'] / 100
res['seuil_PRIX_Gain'] = round(p / (1 - p), 3) if p < 1 else None
(O / 'libre120_resultats.json').write_text(json.dumps(res, indent=1, default=str))
print('TERMINE - evaluation unique faite')
