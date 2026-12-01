#!/usr/bin/env python3
"""MA-063 Axe A: audit des familles sur les candidats etiquetes
MA-059/060, en PnL TOTAL (convention MA-054) uniquement.
Denominateurs explicites: par candidat rejoue en isolation."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_063'); O.mkdir(parents=True, exist_ok=True)
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T['pnl_total'] = T.engine_pnl_par_unite * T.engine_depth * 0.01
D = pd.read_csv('docs/checkpoints/MA_060/dense_outcome_labels.csv', parse_dates=['ts_candidate'])
D['family'] = 'DENSE_EXCURSION'
T = pd.concat([T, D.rename(columns={'engine_pnl_par_unite': 'engine_pnl_par_unite'})], ignore_index=True)
lignes = []
for (fam, per), d in T.assign(periode=np.where(pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01'), 'dev', 'test')).groupby(['family', 'periode']):
    p = d.pnl_total; g, l = p[p > 0].sum(), -p[p < 0].sum()
    lignes.append({'famille': fam, 'periode': per, 'candidats': len(d), 'gagnants': int((p > 0).sum()), 'perdants': int((p < 0).sum()),
                   'pnl_total': round(float(p.sum()), 2), 'expectancy_par_candidat': round(float(p.mean()), 4),
                   'profit_factor': round(float(g / l), 3) if l > 0 else None, 'pire_candidat': round(float(p.min()), 2),
                   'hard_stop_pct': round(float((d.engine_motif == 'HARD_STOP').mean() * 100), 2),
                   'profondeur_moy': round(float(d.engine_depth.mean()), 2), 'duree_med_min': round(float(d.engine_duree_min.median()), 1)})
R = pd.DataFrame(lignes); R.to_csv(O / 'signal_universe_audit.csv', index=False); print(R.to_string())
