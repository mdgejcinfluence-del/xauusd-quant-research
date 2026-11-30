#!/usr/bin/env python3
"""MA-048 etape E: evaluation du trigger tick vs MA-045 (memes
tolerances +-15 min pour comparabilite, plus fenetre tick +-60 s)."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_048')
def evaluer(S, tol_s):
    E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
    det = 0; err = []
    for _, r in E.iterrows():
        m = S[(S.side == r.side) & (abs((S.time - r.open_time_first).dt.total_seconds()) <= tol_s)]
        if len(m): det += 1; err.append(float(abs((m.time - r.open_time_first).dt.total_seconds()).min()))
    fp = sum(1 for _, s in S.iterrows() if not len(E[(E.side == s.side) & (abs((E.open_time_first - s.time).dt.total_seconds()) <= tol_s)]))
    return {'signaux': int(len(S)), 'recall': round(det / len(E), 3), 'faux': int(fp),
            'erreur_mediane_s': float(pd.Series(err).median()) if err else None, 'ratio_signaux_reels': round(len(S) / len(E), 2)}
def main():
    S = pd.read_csv(O / 'tick_candidate_signals.csv', parse_dates=['time'])
    res = {'tick_rebond0.5_spread0.45_tol15min': evaluer(S, 900), 'tick_rebond0.5_spread0.45_tol60s': evaluer(S, 60),
           'reference_MA045': {'signaux': 603, 'recall': 0.628, 'faux': 506, 'erreur_mediane_s': 118, 'note': 'trigger retournement M1 (TRIGGER_EVALUATION MA-045)'}}
    pd.DataFrame([{'variante': k, **{kk: vv for kk, vv in v.items() if kk != 'note'}} for k, v in res.items()]).to_csv(O / 'tick_trigger_candidate_results.csv', index=False)
    (O / 'TRIGGER_TICK_EVAL.json').write_text(json.dumps(res, indent=1)); print(res)
if __name__ == '__main__': main()
