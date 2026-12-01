#!/usr/bin/env python3
"""MA-059: jeu d entrainement: candidats + features + label
imitation (meme cote a +-60 s d un seed trader; zone ambigue
+-180 s exclue) + label outcome moteur + couverture des seeds."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_059')
def construire():
    C = pd.read_csv(O / 'candidate_entry_universe.csv', parse_dates=['ts_candidate'])
    X = pd.read_csv(O / 'entry_detection_features.csv'); L = pd.read_csv(O / 'engine_outcome_labels.csv')
    S = pd.read_csv(O / 'trader003_seed_entry_labels.csv', parse_dates=['entry_time'])
    B = pd.read_csv('docs/checkpoints/MA_058/trader003_baskets_normalized.csv', parse_dates=['open_first', 'close_last'])
    seed_t = {'buy': np.sort(pd.to_datetime(S[S.side == 'buy'].entry_time).astype('datetime64[ns]').astype('int64').to_numpy() // 10**9),
              'sell': np.sort(pd.to_datetime(S[S.side == 'sell'].entry_time).astype('datetime64[ns]').astype('int64').to_numpy() // 10**9)}
    def plus_proche(t, cote):
        a = seed_t[cote]; i = np.searchsorted(a, t)
        d = [abs(a[j] - t) for j in (i - 1, i) if 0 <= j < len(a)]
        return min(d) if d else 10**9
    tt = pd.to_datetime(C.ts_candidate).astype('datetime64[ns]').astype('int64').to_numpy() // 10**9
    C['dist_seed_s'] = [plus_proche(t, c) for t, c in zip(tt, C.side_candidate)]
    C['imitation_label'] = np.where(C.dist_seed_s <= 60, 1, 0)
    C['ambigu'] = C.dist_seed_s.between(61, 180)
    D = C.merge(X, on='candidate_id').merge(L, on='candidate_id', how='left')
    D.to_csv(O / 'entry_detection_training_set.csv', index=False)
    couverts = 0
    for _, s in S.iterrows():
        m = C[(C.side_candidate == s.side) & (abs((C.ts_candidate - s.entry_time).dt.total_seconds()) <= 60)]
        couverts += len(m) > 0
    print('candidats:', len(C), '| positifs imitation:', int(C.imitation_label.sum()), '| ambigus exclus a l entrainement:', int(C.ambigu.sum()))
    print('couverture seeds (+-60 s, meme cote):', couverts, '/', len(S), '=', round(couverts / len(S) * 100, 1), '%')
    return D
if __name__ == '__main__': construire()
