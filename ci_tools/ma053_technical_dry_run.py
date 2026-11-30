#!/usr/bin/env python3
"""MA-053 dry-run technique — TECHNICAL_DRY_RUN_ONLY.
Chaine complete sur donnees synthetiques deterministes (graine fixe):
schema evenements -> features -> triple-barrier -> purged CV ->
registre -> PBO/DSR squelettes. Aucune interpretation economique."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma053_build_event_universe import convertir
from ma053_triple_barrier_labeler import etiqueter_univers
from ma053_build_feature_store import construire
from ma053_feature_registry import exporter_registre
from ma053_purged_cv import rapport_splits
from ma053_experiment_registry import enregistrer
from ma053_pbo_dsr import deflated_sharpe_ratio, probability_of_backtest_overfitting

O = pathlib.Path('docs/checkpoints/MA_053'); O.mkdir(parents=True, exist_ok=True)
def main():
    rng = np.random.default_rng(42)
    idx = pd.date_range('2026-09-24 08:00', periods=7200, freq='1s')
    mid = 4000 + np.cumsum(rng.normal(0, 0.05, len(idx)))
    G = pd.DataFrame({'bid': mid - 0.17, 'ask': mid + 0.17}, index=idx)
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    signaux = pd.DataFrame({'time': [idx[600], idx[2400], idx[4200], idx[6000]],
                            'side': ['buy', 'sell', 'buy', 'sell']})
    E = convertir(signaux, G, 'DRYRUN', 'v0', 'ma053_technical_dry_run', {'note': 'synthetique'}, 'synthetic')
    F = construire(E, G); exporter_registre(str(O / 'feature_registry.csv'))
    L = etiqueter_univers(E, G, tp_usd=1.6, sl_usd=2.5, vertical_s=900)
    ev_lab = E.merge(L, on='event_id')
    S = rapport_splits(ev_lab[['event_id', 'label_start_ts', 'label_end_ts']], n_splits=2, embargo_seconds=900)
    matrice = rng.normal(0, 1, (200, 4))
    rapport = {'marque': 'TECHNICAL_DRY_RUN_ONLY', 'evenements': len(E), 'features': F.shape[1] - 2,
               'labels': L.label.value_counts().to_dict(), 'splits': S.to_dict('records'),
               'dsr_squelette': deflated_sharpe_ratio(rng.normal(0.01, 1, 100), n_essais=296),
               'pbo_squelette': probability_of_backtest_overfitting(matrice)}
    enregistrer({'script': 'ma053_technical_dry_run.py', 'config': {'marque': 'TECHNICAL_DRY_RUN_ONLY'},
                 'result_status': 'technical_only', 'notes': 'aucune interpretation economique'})
    (O / 'DRY_RUN.json').write_text(json.dumps(rapport, indent=1, default=str))
    print(json.dumps(rapport, indent=1, default=str)[:900])
if __name__ == '__main__': main()
