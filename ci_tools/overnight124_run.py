#!/usr/bin/env python3
"""OVERNIGHT-124: execution unique selon SPEC_OVERNIGHT_124.json (sha ee50fded).
Long USTECH cloture RTH -> ouverture RTH suivante. Aucun parametre."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from scipy import stats
from prop_moteur import O

fichiers = sorted(glob.glob(str(O / 'USTECH/BARS1_USATECH_*.csv.gz')))
D = pd.concat([pd.read_csv(f, parse_dates=['ts'], usecols=['ts', 'c']) for f in fichiers])
D = D.drop_duplicates('ts').sort_values('ts')
D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
D['date'] = D.et.dt.date.astype(str)
D['minute'] = D.et.dt.hour * 60 + D.et.dt.minute
rth = D[(D.minute >= 570) & (D.minute < 960)]
J = pd.DataFrame({'ouv': rth.groupby('date').c.first(), 'clo': rth.groupby('date').c.last()}).dropna()
J['r_nuit'] = np.log(J.ouv.shift(-1) / J.clo)          # entree cloture J -> sortie ouverture J+1
J['r_seance'] = np.log(J.clo / J.ouv)                   # comparateur jambe seance
J['r_bh'] = np.log(J.clo.shift(-1) / J.clo)             # comparateur buy & hold close->close
J = J.dropna(subset=['r_nuit'])
J['annee'] = J.index.str[:4]

def stats_serie(r, cout_bp):
    net = r - cout_bp / 10000.0
    eq = np.exp(net.cumsum())
    dd = float((eq / eq.cummax() - 1).min() * 100)
    gains = float(net[net > 0].sum()); pertes = float(-net[net < 0].sum())
    sharpe = float(net.mean() / net.std() * np.sqrt(252)) if net.std() > 0 else 0.0
    t, p = stats.ttest_1samp(net, 0.0, alternative='greater')
    return {'n': int(len(net)), 'moy_bp_par_nuit': round(float(net.mean() * 10000), 3),
            'total_pct': round(float((eq.iloc[-1] - 1) * 100), 2), 'pf': round(gains / pertes, 3) if pertes > 0 else None,
            'sharpe': round(sharpe, 3), 'dd_max_pct': round(dd, 2),
            'pct_nuits_positives': round(float((net > 0).mean() * 100), 1),
            't': round(float(t), 3), 'p_unilateral': float(p)}

res = {'test': 'OVERNIGHT-124', 'jours_RTH': int(len(J)), 'periode': f"{J.index.min()} -> {J.index.max()}",
       'scenarios': {f"{c}bp": stats_serie(J.r_nuit, c) for c in [0, 1, 2, 5, 10]},
       'comparateurs_bruts_0bp': {'buy_and_hold': stats_serie(J.r_bh, 0), 'jambe_seance_seule': stats_serie(J.r_seance, 0)},
       'par_annee_5bp': {}}
for a, g in J.groupby('annee'):
    s = stats_serie(g.r_nuit, 5)
    res['par_annee_5bp'][a] = {'n': s['n'], 'moy_bp': s['moy_bp_par_nuit'], 'total_pct': s['total_pct']}
# cout d'equilibre: moyenne brute en bp
res['cout_equilibre_bp_par_nuit'] = round(float(J.r_nuit.mean() * 10000), 3)
p5 = res['scenarios']['5bp']
criteres = {'n>=800': p5['n'] >= 800, 'moy>0': p5['moy_bp_par_nuit'] > 0, 'total>0': p5['total_pct'] > 0,
            'pf>1': (p5['pf'] or 0) > 1, 'sharpe>0': p5['sharpe'] > 0, 'dd>-30%': p5['dd_max_pct'] > -30,
            'annees_positives>=3/5': sum(1 for v in res['par_annee_5bp'].values() if v['total_pct'] > 0) >= 3,
            'p<0.000403': p5['p_unilateral'] < 0.05 / 124}
res['criteres'] = criteres
res['verdict'] = 'SURVIT (non valide, forward demo requis)' if all(criteres.values()) else 'REJETEE'
(O / 'overnight124_resultats.json').write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
