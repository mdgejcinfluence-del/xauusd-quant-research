#!/usr/bin/env python3
"""MA-060 Axe B: couverture des seeds par l'univers elargi
(v2 MA-059 + DENSE_EXCURSION), par periode dev/test."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_060')
C2 = pd.read_csv('docs/checkpoints/MA_059/candidate_entry_universe.csv', parse_dates=['ts_candidate'])
DENSE = pd.read_csv(O / 'dense_excursion_candidates.csv', parse_dates=['ts_candidate'])
S = pd.read_csv('docs/checkpoints/MA_059/trader003_seed_entry_labels.csv', parse_dates=['entry_time'])
def couverture(C, nom):
    lignes = []
    for per, borne in [('dev', pd.Timestamp('2026-11-01')), ('test', None)]:
        S2 = S[S.entry_time < borne] if borne is not None else S[S.entry_time >= pd.Timestamp('2026-11-01')]
        ok = 0
        for _, s in S2.iterrows():
            m = C[(C.side_candidate == s.side) & (abs((C.ts_candidate - s.entry_time).dt.total_seconds()) <= 60)]
            ok += len(m) > 0
        lignes.append({'univers': nom, 'periode': per, 'seeds': len(S2), 'couverts': int(ok), 'couverture_pct': round(ok / len(S2) * 100, 1)})
    return lignes
C3 = pd.concat([C2[['ts_candidate', 'side_candidate']], DENSE[['ts_candidate', 'side_candidate']]])
R = pd.DataFrame(couverture(C2, 'v2_MA059') + couverture(C3, 'v3_+DENSE'))
R.to_csv(O / 'coverage_v3.csv', index=False); print(R.to_string())
