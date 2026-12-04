#!/usr/bin/env python3
"""VERIF-127 suite: P(passage en <=3/6/9/12 mois) et P(echec DD 6%) sous reglement
Hyper Growth (cible +10%, DD statique -6%, pause -3%), ORB-125 inchangee.
Cas: (a) historique couts 3/4bp, (b) hasard conditionne 1000 series couts 3/4bp,
(c) avantage divise par 2 couts 3/4bp. Mois = 21 jours de trading."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import O

SEUILS = {63: 'le_3_mois', 126: 'le_6_mois', 189: 'le_9_mois', 252: 'le_12_mois'}

def marche(pnl, departs):
    """retourne liste (issue, duree) pour chaque depart."""
    out = []
    for s in departs:
        eq = 0.0; jours = 0; pause = False; issue = ('inacheve', None)
        for i in range(s, len(pnl)):
            jours += 1
            if pause: pause = False; continue
            eq += pnl[i]
            if pnl[i] <= -0.03: pause = True
            if eq <= -0.06: issue = ('echec_dd', jours); break
            if eq >= 0.10: issue = ('passe', jours); break
        out.append(issue)
    return out

def resume(issues):
    n = len(issues)
    r = {'fenetres': n}
    for j, cle in SEUILS.items():
        r[f'p_passe_{cle}_pct_toutes'] = round(sum(1 for x in issues if x[0] == 'passe' and x[1] <= j) / n * 100, 1)
    r['p_echec_dd_pct_toutes'] = round(sum(1 for x in issues if x[0] == 'echec_dd') / n * 100, 1)
    r['p_inacheve_pct'] = round(sum(1 for x in issues if x[0] == 'inacheve') / n * 100, 1)
    term = [x for x in issues if x[0] != 'inacheve']
    r['p_passe_sur_terminees_pct'] = round(sum(1 for x in term if x[0] == 'passe') / len(term) * 100, 1) if term else None
    return r

# (a) et (c): vrais trades
T = pd.read_csv(O / 'orb125_trades.csv', parse_dates=['date'])
cas = {}
for cout in [3, 4]:
    R = (T.ret_brut - cout / 10000.0) / (T.risque_pct / 100.0)
    pj = (R.groupby(T.date.dt.date).sum() * 0.005).values
    cas[f'a_orb_historique_{cout}bp'] = resume(marche(pj, range(len(pj))))
    Radj = R - 0.5 * R.mean()
    pja = (Radj.groupby(T.date.dt.date).sum() * 0.005).values
    cas[f'c_avantage_div2_{cout}bp'] = resume(marche(pja, range(len(pja))))
print('historiques faits', flush=True)

# (b) hasard: reconstruire les traits (memes jours/heures/stops)
fichiers = sorted(glob.glob(str(O / 'USTECH/BARS1_USATECH_*.csv.gz')))
D = pd.concat([pd.read_csv(f, parse_dates=['ts'], usecols=['ts', 'o', 'h', 'l', 'c']) for f in fichiers])
D = D.drop_duplicates('ts').sort_values('ts').reset_index(drop=True)
D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
D['date'] = D.et.dt.date.astype(str); D['minute'] = D.et.dt.hour * 60 + D.et.dt.minute
rth = D[(D.minute >= 570) & (D.minute < 960)]
traits = []
for date, g in rth.groupby('date'):
    g = g.reset_index(drop=True)
    orng = g[g.minute < 600]
    if len(orng) < 25: continue
    hi, lo = float(orng.h.max()), float(orng.l.min()); ouv = float(orng.o.iloc[0])
    if ouv <= 0 or hi <= lo or (hi - lo) / ouv > 0.015: continue
    ei = None; pe = np.nan
    for i, row in g[g.minute >= 600].iterrows():
        if row.c > hi or row.c < lo: ei, pe = i, float(row.c); break
    if ei is None: continue
    dist = abs(pe - (lo if pe > hi else hi)) / pe
    traits.append({'pe': pe, 'dist': dist, 'ei': int(ei), 'h': g.h.values.copy(), 'l': g.l.values.copy(), 'c': g.c.values.copy()})

def R_hasard(t, sens):
    pe, dist = t['pe'], t['dist']; stop = pe * (1 - sens * dist)
    for k in range(t['ei'] + 1, len(t['c'])):
        if sens == 1 and t['l'][k] <= stop: return -1.0
        if sens == -1 and t['h'][k] >= stop: return -1.0
    return sens * (float(t['c'][-1]) / pe - 1) / dist

rng = np.random.default_rng(127)
MAT = np.empty((1000, len(traits)))
for k, t in enumerate(traits):
    sens = np.where(rng.random(1000) < 0.5, 1, -1)
    MAT[:, k] = [R_hasard(t, int(s)) for s in sens]
print('matrice hasard faite', flush=True)
for cout in [3, 4]:
    # R net: R - cout_bp en fraction de prix / dist
    dists = np.array([t['dist'] for t in traits])
    MATn = MAT - (cout / 10000.0) / dists
    issues = []
    for serie in range(1000):
        pnl = MATn[serie] * 0.005
        issues.extend(marche(pnl, range(0, len(pnl), 63)))
    cas[f'b_hasard_{cout}bp'] = resume(issues)
    print('hasard', cout, 'fait', flush=True)

out = {'test': 'VERIF-127-DUREES', 'reglement': 'Hyper Growth: cible +10%, DD statique -6%, pause -3%, temps illimite; mois=21 jours de trading; fenetres historiques: depart chaque jour; hasard: 1000 series x departs espaces 63j', 'cas': cas}
(O / 'verif127_durees.json').write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
