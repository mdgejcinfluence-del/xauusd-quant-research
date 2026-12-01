#!/usr/bin/env python3
"""MA-059 Approche A: imitation (logistique + arbre profondeur 3),
split chronologique (train < 1er nov., test >=). Metriques de
classement seulement — l imitation ne prouve pas un edge."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import roc_auc_score, precision_score, recall_score
O = pathlib.Path('docs/checkpoints/MA_059')
FEATURES = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_5m', 'drop_5m', 'range_15m', 'range_5m', 'dist_ema20', 'spread', 'vol_15m', 'hour', 'seconde', 'signe', 'bounce_orientee', 'ret_60s_oriente', 'dist_ema_oriente']
def preparer():
    D = pd.read_csv(O / 'entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    D = D[~D.ambigu].dropna(subset=FEATURES + ['engine_pnl_par_unite'])
    return D
def entrainer(D, cible):
    tr = D[D.ts_candidate < '2026-11-01']; te = D[D.ts_candidate >= '2026-11-01']
    mu, sd = tr[FEATURES].mean(), tr[FEATURES].std().replace(0, 1)
    resultats = {}
    for nom, m in [('logistique', LogisticRegression(max_iter=1000, class_weight='balanced')),
                   ('arbre3', DecisionTreeClassifier(max_depth=3, class_weight='balanced', random_state=0))]:
        m.fit(((tr[FEATURES] - mu) / sd) if nom == 'logistique' else tr[FEATURES], tr[cible])
        X = ((te[FEATURES] - mu) / sd) if nom == 'logistique' else te[FEATURES]
        p = m.predict_proba(X)[:, 1]; pred = (p >= 0.5).astype(int)
        resultats[nom] = {'modele': m, 'mu': mu, 'sd': sd, 'proba_test': p,
                          'auc': round(float(roc_auc_score(te[cible], p)), 3) if te[cible].nunique() > 1 else None,
                          'precision': round(float(precision_score(te[cible], pred, zero_division=0)), 3),
                          'recall': round(float(recall_score(te[cible], pred, zero_division=0)), 3),
                          'selection_test': int(pred.sum())}
        print(cible, nom, resultats[nom])
    return tr, te, resultats
if __name__ == '__main__':
    D = preparer(); print('train/test:', (D.ts_candidate < '2026-11-01').sum(), (D.ts_candidate >= '2026-11-01').sum(), '| positifs imitation train:', int(D[D.ts_candidate < '2026-11-01'].imitation_label.sum()))
    entrainer(D, 'imitation_label')
