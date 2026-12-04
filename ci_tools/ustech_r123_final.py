#!/usr/bin/env python3
"""Phase finale: lecture UNIQUE du test + annees + challenge +
Bonferroni. Ne relancer sous aucun pretexte."""
import json, sys, math
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import metriques, O
T = pd.read_csv(O / 'r123_trades.csv', parse_dates=['t_entree'])
def challenge(T, risque):
    if not len(T): return {}
    T = T.sort_values('t_entree').reset_index(drop=True)
    debuts = pd.date_range(T.t_entree.iloc[0].normalize(), T.t_entree.iloc[-1].normalize(), freq='D')
    issues = {'reussite': 0, 'echec_dd': 0, 'echec_jour': 0, 'delai': 0}; durees = []
    for d0 in debuts:
        W = T[(T.t_entree >= d0) & (T.t_entree < d0 + pd.Timedelta(days=60))]
        if not len(W): continue
        eq = 100.0; issue = 'delai'; jour = None; perte_j = 0.0; eq_jour0 = 100.0; bloque = False; duree = 60
        for k, tr in enumerate(W.itertuples()):
            jj = tr.date_et
            if jj != jour: jour, perte_j, eq_jour0, bloque = jj, 0.0, eq, False
            if bloque: continue
            eq_pire = eq * (1 + tr.pire_R * risque)
            if eq_pire <= 92.0: issue = 'echec_dd'; duree = (tr.t_entree - d0).days; break
            eq *= (1 + tr.R2x * risque); perte_j += min(0.0, tr.R2x * risque * eq_jour0)
            if eq <= 92.0: issue = 'echec_dd'; duree = (tr.t_entree - d0).days; break
            if perte_j <= -0.04 * eq_jour0: issue = 'echec_jour'; duree = (tr.t_entree - d0).days; break
            if eq >= 115.0: issue = 'reussite'; duree = (tr.t_entree - d0).days; break
        issues[issue] += 1
        if issue != 'delai': durees.append(duree)
    n = sum(issues.values())
    return {'fenetres': n, **{k: round(v / n * 100, 1) for k, v in issues.items()}, 'duree_mediane_j': float(np.median(durees)) if durees else None}
res = {}
for regle in ('R1', 'R2', 'R3'):
    S = T[T.regle == regle]
    vt = S[S.segment.isin(['val', 'test'])]
    R = vt.R2x.values
    tstat = float(R.mean() / (R.std(ddof=1) / np.sqrt(len(R)))) if len(R) > 2 else 0.0
    p_norm = math.erfc(abs(tstat) / math.sqrt(2))
    res[regle] = {'total': metriques(S), 'dev': metriques(S[S.segment == 'dev']), 'val': metriques(S[S.segment == 'val']),
                  'test': metriques(S[S.segment == 'test']),
                  'par_annee': {str(a): metriques(g) for a, g in S.groupby('annee')},
                  'par_mois': {str(m): metriques(g) for m, g in S.groupby('mois')},
                  'esperance_1x_test': metriques(S[S.segment == 'test'], 'R1x')['esperance_R'],
                  'esperance_3x_test': metriques(S[S.segment == 'test'], 'R3x')['esperance_R'],
                  'bonferroni': {'t': round(tstat, 2), 'p_approx_normale': p_norm, 'seuil_0.05/109': 0.05 / 109, 'significatif': bool(p_norm < 0.05 / 109 and R.mean() > 0)},
                  'challenge_05': challenge(vt, 0.005), 'challenge_1': challenge(vt, 0.01)}
    m = res[regle]
    print(regle, 'TEST n', m['test']['n'], 'esp', m['test']['esperance_R'], 'PF', m['test']['profit_factor'], '| 2022 esp', m['par_annee'].get('2022', {}).get('esperance_R'), '| challenge1%', m['challenge_1'], flush=True)
(O / 'r123_resultats_finaux.json').write_text(json.dumps(res, indent=1, default=str))
print('TEST LU UNE FOIS - FINAL TERMINE')
