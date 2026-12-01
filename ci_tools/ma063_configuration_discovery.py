#!/usr/bin/env python3
"""MA-063 Axe D/E: configurations (arbre profondeur 3 + cellules
volatilite x excursion) et prototype Signal Quality: logistique
dev (cible outcome moteur), recommandations apprises sur dev
(terciles du score), evaluees sur test en PnL total."""
import pathlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import roc_auc_score
O = pathlib.Path('docs/checkpoints/MA_063')
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T = T[~T.ambigu].dropna(subset=['vol_15m']).copy()
T['pnl_total'] = T.engine_pnl_par_unite * T.engine_depth * 0.01
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')].copy(); test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')].copy()
y = (dev.engine_label == 'engine_positive').astype(int)
arbre = DecisionTreeClassifier(max_depth=3, class_weight='balanced', random_state=0).fit(dev[FEAT], y)
print(export_text(arbre, feature_names=FEAT, max_depth=3))
q = dev.range_15m.quantile([1/3, 2/3])
for nom, d in [('dev', dev), ('test', test)]:
    d2 = d.assign(tercile=np.where(d.range_15m <= q.iloc[0], 'basse', np.where(d.range_15m <= q.iloc[1], 'moyenne', 'elevee')),
                  excursion=pd.cut(d.dist_ema_oriente, [-30, -3, 0, 30], labels=['contraire_forte', 'contraire_faible', 'dans_le_sens']))
    print(d2.groupby(['tercile', 'excursion'], observed=True).agg(n=('pnl_total', 'size'), exp=('pnl_total', 'mean'), hs=('engine_motif', lambda m: (m == 'HARD_STOP').mean() * 100)).round(4).to_string())
mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
modele = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
for nom, d in [('dev', dev), ('test', test)]:
    p = modele.predict_proba((d[FEAT] - mu) / sd)[:, 1]
    print(nom, 'AUC qualite:', round(float(roc_auc_score((d.engine_label == 'engine_positive').astype(int), p)), 3), '| score moyen gagnants/perdants (total):',
          round(float(pd.Series(p).groupby(d.pnl_total > 0).mean().diff().iloc[-1]), 4) if False else '')
qs = np.quantile(modele.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
test_p = modele.predict_proba((test[FEAT] - mu) / sd)[:, 1]
test = test.assign(score=test_p, recommandation=np.where(test_p >= qs[1], 'ACCEPT', np.where(test_p <= qs[0], 'REJECT', 'UNCERTAIN')))
lignes = []
for rec, d in test.groupby('recommandation'):
    lignes.append({'recommandation': rec, 'n': len(d), 'expectancy_totale': round(d.pnl_total.mean(), 4), 'hard_stop_pct': round((d.engine_motif == 'HARD_STOP').mean() * 100, 2)})
R = pd.DataFrame(lignes); R.to_csv(O / 'quality_recommendations_test.csv', index=False); print(R.to_string())
print('seuils de score (dev):', qs.round(3))
