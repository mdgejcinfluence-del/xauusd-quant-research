#!/usr/bin/env python3
"""ORB-125: execution unique selon SPEC_ORB_125.json (sha 1be26409)."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from scipy import stats
from prop_moteur import O

fichiers = sorted(glob.glob(str(O / 'USTECH/BARS1_USATECH_*.csv.gz')))
D = pd.concat([pd.read_csv(f, parse_dates=['ts'], usecols=['ts', 'o', 'h', 'l', 'c']) for f in fichiers])
D = D.drop_duplicates('ts').sort_values('ts').reset_index(drop=True)
D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
D['date'] = D.et.dt.date.astype(str)
D['minute'] = D.et.dt.hour * 60 + D.et.dt.minute
rth = D[(D.minute >= 570) & (D.minute < 960)].copy()

trades = []
for date, g in rth.groupby('date'):
    g = g.reset_index(drop=True)
    orng = g[g.minute < 600]
    if len(orng) < 25: continue
    hi, lo = float(orng.h.max()), float(orng.l.min())
    ouv = float(orng.o.iloc[0]); largeur = hi - lo
    if ouv <= 0 or largeur <= 0 or largeur / ouv > 0.015: continue
    reste = g[g.minute >= 600]
    entree_idx = None; direction = 0; prix_entree = np.nan
    for i, row in reste.iterrows():
        if row.c > hi: entree_idx, direction, prix_entree = i, 1, float(row.c); break
        if row.c < lo: entree_idx, direction, prix_entree = i, -1, float(row.c); break
    if entree_idx is None: continue
    stop = lo if direction == 1 else hi
    sortie = float(g.c.iloc[-1]); motif = 'cloture'
    apres = g.loc[g.index > entree_idx]
    for _, row in apres.iterrows():
        if direction == 1 and row.l <= stop: sortie, motif = stop, 'stop'; break
        if direction == -1 and row.h >= stop: sortie, motif = stop, 'stop'; break
    ret = direction * (sortie / prix_entree - 1)
    risque = largeur / prix_entree
    trades.append({'date': date, 'annee': date[:4], 'dir': 'long' if direction == 1 else 'short',
                   'ret_brut': ret, 'R_brut': ret / risque, 'risque_pct': risque * 100, 'motif': motif})
T = pd.DataFrame(trades)

def bilan(df, cout_bp):
    r = df.copy()
    r['ret_net'] = r.ret_brut - cout_bp / 10000.0
    r['R_net'] = r.ret_net / (r.risque_pct / 100.0)
    gains = float(r.R_net[r.R_net > 0].sum()); pertes = float(-r.R_net[r.R_net < 0].sum())
    t, p = stats.ttest_1samp(r.R_net, 0.0, alternative='greater') if len(r) > 2 else (np.nan, np.nan)
    # Sharpe journalier: jours sans trade = 0, risque 0,5% par trade
    jours = pd.Series(0.0, index=sorted(rth.date.unique()))
    par_jour = (r.R_net * 0.005).groupby(r.date).sum()
    jours.loc[par_jour.index] = par_jour.values
    eq = (1 + jours).cumprod()
    sharpe = float(jours.mean() / jours.std() * np.sqrt(252)) if jours.std() > 0 else 0.0
    return {'n': int(len(r)), 'esperance_R': round(float(r.R_net.mean()), 4),
            'total_R': round(float(r.R_net.sum()), 1), 'pf': round(gains / pertes, 3) if pertes > 0 else None,
            'win_pct': round(float((r.R_net > 0).mean() * 100), 1), 'sharpe_journalier_risque0.5pct': round(sharpe, 3),
            'total_pct_compte_risque0.5pct': round(float((eq.iloc[-1] - 1) * 100), 2),
            'dd_pct_compte': round(float((eq / eq.cummax() - 1).min() * 100), 2),
            'pire_jour_pct_compte': round(float(jours.min() * 100), 3),
            't': round(float(t), 3), 'p': float(p)}

res = {'test': 'ORB-125', 'trades': int(len(T)),
       'scenarios': {f"{c}bp": bilan(T, c) for c in [0, 2, 5, 10]},
       'par_annee_2bp': {}, 'par_direction_2bp': {}, 'motifs': T.motif.value_counts().to_dict(),
       'risque_moyen_pct_par_trade': round(float(T.risque_pct.mean()), 3)}
for a, g in T.groupby('annee'): res['par_annee_2bp'][a] = bilan(g, 2)
for d, g in T.groupby('dir'): res['par_direction_2bp'][d] = bilan(g, 2)
b = res['scenarios']['2bp']
criteres = {'n>=300': b['n'] >= 300, 'esperance_R>0': b['esperance_R'] > 0, 'pf>1': (b['pf'] or 0) > 1,
            'total>0': b['total_R'] > 0, 'sharpe>0': b['sharpe_journalier_risque0.5pct'] > 0,
            'annees_positives>=3/5': sum(1 for v in res['par_annee_2bp'].values() if v['total_R'] > 0) >= 3,
            'p<0.0004': b['p'] < 0.05 / 125}
res['criteres'] = criteres
res['verdict'] = 'SURVIT (non valide, forward demo requis)' if all(criteres.values()) else 'REJETEE'
T.to_csv(O / 'orb125_trades.csv', index=False)
(O / 'orb125_resultats.json').write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
