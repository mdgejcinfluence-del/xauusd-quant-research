#!/usr/bin/env python3
"""MA-062 Axe B: contexte de volatilite (features MA-061 inchangees)
en terciles calcules sur dev: frequence des instants proches des
seeds, stabilite dev/test, et dangerosite moteur par tercile.
Filtre de contexte/risque — jamais un declencheur d'entree."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_062'); O.mkdir(parents=True, exist_ok=True)
T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
T = T[~T.ambigu]
dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]; test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')]
q1, q2 = dev.range_15m.quantile([1/3, 2/3])
def tercile(d):
    return np.where(d.range_15m <= q1, 'vol_basse', np.where(d.range_15m <= q2, 'vol_moyenne', 'vol_elevee'))
lignes = []
for per, d in [('dev', dev), ('test', test)]:
    d = d.assign(tercile=tercile(d))
    for nom, g in d.groupby('tercile'):
        lignes.append({'periode': per, 'tercile': nom, 'candidats': len(g), 'part_proches_seed_pct': round(g.imitation_label.mean() * 100, 2),
                       'expectancy_totale_moteur': round((g.engine_pnl_par_unite * g.engine_depth * 0.01).mean(), 4),
                       'taux_hard_stop_pct': round((g.engine_motif == 'HARD_STOP').mean() * 100, 2)})
R = pd.DataFrame(lignes); R.to_csv(O / 'volatility_terciles.csv', index=False); print(R.to_string())
print('seuils terciles (dev):', round(q1, 2), round(q2, 2))
