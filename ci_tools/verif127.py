#!/usr/bin/env python3
"""Verifications CHALLENGE-127 (sans modifier ORB-125):
2) baseline hasard conditionne (memes jours/heures/stops, direction aleatoire), 1000 series;
3) sensibilite esperance x couts sous reglement The5ers-type;
4) puissance statistique."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import O

rng = np.random.default_rng(127)
# --- reconstruire les traits ORB-125 (memes regles figees) + traits pour hasard ---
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
    reste = g[g.minute >= 600]
    ei = None; sens = 0; pe = np.nan
    for i, row in reste.iterrows():
        if row.c > hi: ei, sens, pe = i, 1, float(row.c); break
        if row.c < lo: ei, sens, pe = i, -1, float(row.c); break
    if ei is None: continue
    stop = lo if sens == 1 else hi
    dist = abs(pe - stop) / pe
    apres = g.loc[g.index > ei]
    traits.append({'date': date, 'ei_pos': int(g.index.get_loc(ei)) if hasattr(g.index, 'get_loc') else None,
                   'sens': sens, 'pe': pe, 'stop': stop, 'dist': dist,
                   'h': g.h.values.copy(), 'l': g.l.values.copy(), 'c': g.c.values.copy(), 'ei': int(ei)})
print('traits:', len(traits), flush=True)

def sortie_R(t, sens):
    pe, dist = t['pe'], t['dist']
    stop = pe * (1 - sens * dist)
    for k in range(t['ei'] + 1, len(t['c'])):
        if sens == 1 and t['l'][k] <= stop: return -1.0
        if sens == -1 and t['h'][k] >= stop: return -1.0
    px = float(t['c'][-1])
    return sens * (px / pe - 1) / dist

def sim_challenge(pnl):
    """pnl: fraction/jour. Reglement The5ers-type: cible +10%, DD statique -6%, pause jour -3% (lendemain sans trade). Depart chaque jour."""
    n = len(pnl); issues = []
    for s in range(n):
        eq = 0.0; bas = 0.0; jours = 0; pause = False; issue = ('inacheve', None)
        for i in range(s, n):
            jours += 1
            if pause: pause = False; continue
            eq += pnl[i]; bas = min(bas, eq)
            if pnl[i] <= -0.03: pause = True
            if eq <= -0.06: issue = ('echec_dd', jours); break
            if eq >= 0.10: issue = ('passe', jours); break
        issues.append(issue)
    term = [x for x in issues if x[0] != 'inacheve']
    pas = [x[1] for x in term if x[0] == 'passe']
    return {'fenetres': n, 'terminees': len(term), 'passe': len(pas),
            'p_passe_terminees': round(len(pas) / len(term) * 100, 1) if term else None,
            'p_echec_dd_terminees': round(sum(1 for x in term if x[0] == 'echec_dd') / len(term) * 100, 1) if term else None,
            'duree_mediane_jours': int(np.median(pas)) if pas else None}

# --- 2) HASARD: 1000 series, directions aleatoires, depart tous les 63 jours (fenetres espacees declarees) ---
res_hasard = []
for s_ in range(1000):
    pnl = np.empty(len(traits))
    for k, t in enumerate(traits):
        sens = 1 if rng.random() < 0.5 else -1
        r = sortie_R(t, sens)
        pnl[k] = (r * t['dist'] - 0.0002) / t['dist'] * 0.005  # R net 2bp * risque 0,5%
    # departs espaces 63 jours pour faisabilite (declare)
    sous = []
    for s in range(0, len(pnl), 63):
        eq = 0.0; jours = 0; issue = ('inacheve', None); pause = False
        for i in range(s, len(pnl)):
            jours += 1
            if pause: pause = False; continue
            eq += pnl[i]
            if pnl[i] <= -0.03: pause = True
            if eq <= -0.06: issue = ('echec_dd', jours); break
            if eq >= 0.10: issue = ('passe', jours); break
        sous.append(issue)
    term = [x for x in sous if x[0] != 'inacheve']; pas = [x[1] for x in term if x[0] == 'passe']
    res_hasard.append({'p': len(pas) / len(term) if term else np.nan, 'med': np.median(pas) if pas else np.nan})
    if s_ % 200 == 0: print('hasard', s_, flush=True)
ph = np.array([r['p'] for r in res_hasard], float); md = np.array([r['med'] for r in res_hasard], float)
hasard = {'series': 1000, 'p_passe_moyenne_pct': round(float(np.nanmean(ph) * 100), 1),
          'p_passe_p5_p95': [round(float(np.nanpercentile(ph, 5) * 100), 1), round(float(np.nanpercentile(ph, 95) * 100), 1)],
          'duree_mediane_moyenne_jours': round(float(np.nanmean(md)), 0) if np.isfinite(md).any() else None,
          'note': 'directions aleatoires memes jours/heures/stops/sorties, 2bp, departs espaces 63j'}

# --- 3) SENSIBILITE sur les vrais trades ORB-125 ---
T = pd.read_csv(O / 'orb125_trades.csv', parse_dates=['date'])
sens = {}
for cout in []:
    R = (T.ret_brut - cout / 10000.0) / (T.risque_pct / 100.0)
    par_jour_base = R.groupby(T.date.dt.date).sum()
    for facteur in [1.0, 0.5, 0.0]:
        Radj = R - (1 - facteur) * R.mean()
        pj = (Radj.groupby(T.date.dt.date).sum() * 0.005).reindex(par_jour_base.index).fillna(0).values
        r = sim_challenge(pj)
        sens[f'cout{cout}bp_x{facteur}'] = {'esperance_R': round(float(Radj.mean()), 4), **r}
    print('cout', cout, 'fait', flush=True)

# --- 4) PUISSANCE ---
ancien = json.loads((O / 'verif127_resultats.json').read_text())
sens = ancien['sensibilite']
R2 = (T.ret_brut - 0.0002) / (T.risque_pct / 100.0)
mu, sd = float(R2.mean()), float(R2.std(ddof=1)); d = mu / sd
from scipy import stats as st
n_alpha05 = int(np.ceil(((st.norm.ppf(0.95) + st.norm.ppf(0.80)) / d) ** 2))
n_bonf = int(np.ceil(((st.norm.ppf(1 - 0.05 / 127) + st.norm.ppf(0.80)) / d) ** 2))
n40 = 40
puis = {'moyenne_R_2bp': round(mu, 4), 'ecart_type_R': round(sd, 3), 'effet_d': round(d, 3),
        'n_requis_alpha05_puissance80': n_alpha05, 'n_requis_bonferroni127': n_bonf,
        'trades_8_semaines_approx': n40, 'effet_detectable_8_semaines_R': round(float((st.norm.ppf(0.95) + st.norm.ppf(0.80)) * sd / np.sqrt(n40)), 3),
        'demi_intervalle_confiance_95_8_semaines_R': round(float(1.96 * sd / np.sqrt(n40)), 3)}
out = {'test': 'VERIF-127', 'hasard': hasard, 'sensibilite': sens, 'puissance': puis}
(O / 'verif127_resultats.json').write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
