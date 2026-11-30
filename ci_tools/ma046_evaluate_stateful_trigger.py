#!/usr/bin/env python3
"""MA-046: comparaison baseline MA-045 / retournement MA-044 /
event-price sans state gate / event-price + state gate (metriques du mandat)."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_046')
E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
BASE_F = int(1418)  # faux signaux baseline MA-045 (TRIGGER_EVALUATION.json)
def evaluer(S, nom):
    if not len(S): return {'trigger': nom}
    detectes = 0; erreurs = []
    for _, r in E.iterrows():
        m = S[(S.side == r.side) & (abs((S.time - r.open_time_first).dt.total_seconds()) <= 900)]
        if len(m): detectes += 1; erreurs.append(float(abs((m.time - r.open_time_first).dt.total_seconds()).min()))
    fps = sum(1 for _, s in S.iterrows() if not len(E[(E.side == s.side) & (abs((E.open_time_first - s.time).dt.total_seconds()) <= 900)]))
    t3 = E[E.flow_id == 'T3']; oct_ = E[E.open_time_first.dt.month == 10]
    def recall(sous):
        return round(sum(1 for _, r in sous.iterrows() if len(S[(S.side == r.side) & (abs((S.time - r.open_time_first).dt.total_seconds()) <= 900)])) / max(len(sous), 1), 3)
    return {'trigger': nom, 'signaux': int(len(S)), 'real_entry_recall': round(detectes / len(E), 3),
            'false_signal_count': int(fps), 'false_positive_reduction_vs_baseline_pct': round((1 - fps / BASE_F) * 100, 1),
            'median_time_error_s': float(pd.Series(erreurs).median()) if erreurs else None,
            'signal_ratio_vs_reels': round(len(S) / len(E), 2), 'T3_recall': recall(t3), 'October_recall': recall(oct_),
            'missed_entry_count': int(len(E) - detectes)}
res = []
B = pd.read_csv('docs/checkpoints/MA_045/baseline_signals_hfm.csv', parse_dates=['time']); res.append(evaluer(B, 'baseline_MA043_MA045'))
R = pd.read_csv('docs/checkpoints/MA_045/reversal_signals_hfm.csv', parse_dates=['time']); res.append(evaluer(R, 'retournement_MA044_MA045'))
for nom in ['STATE_ret3_cd30', 'STATE_usd1_cd30', 'STATE_ret3_cd20', 'STATE_ret3_cd45']:
    S = pd.read_csv(O / f'signals_{nom}.csv', parse_dates=['time']); res.append(evaluer(S, nom))
D = pd.DataFrame(res); D.to_csv(O / 'stateful_trigger_results.csv', index=False); print(D.to_string())
