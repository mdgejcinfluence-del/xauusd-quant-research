#!/usr/bin/env python3
"""Phase finale CAL: lecture UNIQUE du test + Bonferroni 112."""
import json, sys, math
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import metriques, O
T = pd.read_csv(O / 'cal_trades.csv', parse_dates=['t_entree'])
res = {}
for regle in ('C1', 'C2', 'C3'):
    S = T[T.regle == regle]
    vt = S[S.segment.isin(['val', 'test'])]
    R = vt.R2x.values
    tstat = float(R.mean() / (R.std(ddof=1) / np.sqrt(len(R)))) if len(R) > 2 else 0.0
    p_norm = math.erfc(abs(tstat) / math.sqrt(2))
    res[regle] = {'total': metriques(S), 'dev': metriques(S[S.segment == 'dev']), 'val': metriques(S[S.segment == 'val']),
                  'test': metriques(S[S.segment == 'test']), 'test_3x': metriques(S[S.segment == 'test'], 'R3x'),
                  'par_annee': {str(a): metriques(g) for a, g in S.groupby('annee')},
                  'bonferroni': {'t': round(tstat, 2), 'p_approx': p_norm, 'seuil_0.05/112': 0.05 / 112, 'significatif_positif': bool(p_norm < 0.05 / 112 and R.mean() > 0)}}
    m = res[regle]
    print(regle, 'TEST n', m['test']['n'], 'esp2x', m['test']['esperance_R'], 'PF', m['test']['profit_factor'], 'esp3x', m['test_3x']['esperance_R'], '| total n', m['total']['n'], flush=True)
(O / 'cal_resultats_finaux.json').write_text(json.dumps(res, indent=1, default=str))
print('TEST LU UNE FOIS - FINAL TERMINE')
