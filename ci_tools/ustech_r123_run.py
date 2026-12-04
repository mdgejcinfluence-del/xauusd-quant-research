#!/usr/bin/env python3
"""Runner R123. Phase devval: metriques dev+validation SEULEMENT
(test verrouille). Phase finale: lecture unique du test + rapport."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ustech_r123 import charger, tf, ajouter_indicateurs, contexte_jour, blocs_jour, blocs_arrays, regle_R1, regle_R2, regle_R3, metriques, executer_np, O
MODE = sys.argv[1]
D = charger()
B5 = tf(D, '5min'); B15 = ajouter_indicateurs(tf(D, '15min'), D)
J = contexte_jour(D, B15); blocs = blocs_jour(D)
t0, t1 = D.ts.iloc[0], D.ts.iloc[-1]
b1 = t0 + 0.50 * (t1 - t0); b2 = t0 + 0.75 * (t1 - t0)
def segment(t): return 'dev' if t < b1 else ('val' if t < b2 else 'test')
if MODE == 'devval':
    T = pd.concat([regle_R1(D, B5, J, blocs), regle_R2(D, B15, J, blocs), regle_R3(D, B15, J, blocs)], ignore_index=True)
    T['segment'] = [segment(t) for t in T.t_entree]; T['annee'] = pd.to_datetime(T.date_et).dt.year; T['mois'] = pd.to_datetime(T.date_et).dt.strftime('%Y-%m')
    T.to_csv(O / 'r123_trades.csv', index=False)
    print('bornes segments: dev <', b1, ' val <', b2, ' test apres')
    print('trades par regle (tous segments, comptage seul):', T.groupby('regle').size().to_dict())
    res = {}
    for regle in ('R1', 'R2', 'R3'):
        S = T[T.regle == regle]
        res[regle] = {'dev': metriques(S[S.segment == 'dev']), 'val': metriques(S[S.segment == 'val']),
                      'dev_par_annee': {str(a): metriques(g) for a, g in S[S.segment == 'dev'].groupby('annee')},
                      'val_par_annee': {str(a): metriques(g) for a, g in S[S.segment == 'val'].groupby('annee')}}
        for seg in ('dev', 'val'):
            m = res[regle][seg]
            print(regle, seg, 'n', m['n'], 'espR2x', m['esperance_R'], 'PF', m['profit_factor'], 'win%', m['taux_reussite'], 'pire', m['pire_trade_R'], 'DD05', m['dd_05'], 'DD1', m['dd_1'], flush=True)
    (O / 'r123_devval.json').write_text(json.dumps(res, indent=1, default=str))
    print('DEVVAL TERMINE (test non lu)')
