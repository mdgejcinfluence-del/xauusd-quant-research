import sys
sys.path.insert(0, 'ci_tools')
import pandas as pd
from ma053_purged_cv import rapport_splits

def test_purge_et_embargo_suppriment_chevauchements():
    ev = pd.DataFrame({'event_id': range(20),
                       'label_start_ts': pd.date_range('2026-09-24', periods=20, freq='1h'),
                       'label_end_ts': pd.date_range('2026-09-24 00:30', periods=20, freq='1h')})
    S = rapport_splits(ev, n_splits=4, embargo_seconds=3600)
    assert (S.n_train_after_purge.iloc[:3] < S.n_train_before_purge.iloc[:3]).all()
    assert S.n_purged.sum() > 0 and S.n_test.sum() == 20
