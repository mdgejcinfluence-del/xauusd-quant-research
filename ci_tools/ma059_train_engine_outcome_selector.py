#!/usr/bin/env python3
"""MA-059 Approche B: selecteur par outcome moteur (cible:
engine_positive). Compare economiquement sur le test: tous,
imitation, outcome, intersection, random meme frequence."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma059_train_imitation_detector import preparer, entrainer
O = pathlib.Path('docs/checkpoints/MA_059')
def economie(D, masque, nom):
    d = D[masque]
    if not len(d): return {'selection': nom, 'n': 0}
    p = d.engine_pnl_par_unite
    return {'selection': nom, 'n': int(len(d)), 'expectancy_par_unite': round(float(p.mean()), 4),
            'pf': round(float(p[p > 0].sum() / -p[p < 0].sum()), 3) if (p < 0).any() else None,
            'win_rate_pct': round(float((p > 0).mean() * 100), 1), 'hard_stops': int((d.engine_motif == 'HARD_STOP').sum()),
            'pire': round(float(p.min()), 2), 'stress_slip_0.05_exp': round(float((p - 0.10).mean()), 4)}
if __name__ == '__main__':
    D = preparer(); D['engine_positive'] = (D.engine_label == 'engine_positive').astype(int)
    _, teI, resI = entrainer(D, 'imitation_label')
    _, teO, resO = entrainer(D, 'engine_positive')
    te = D[D.ts_candidate >= '2026-11-01'].copy()
    te['p_imitation'] = resI['logistique']['proba_test']; te['p_outcome'] = resO['logistique']['proba_test']
    rng = np.random.default_rng(11); lignes = [economie(te, np.ones(len(te), bool), 'tous_candidats_test')]
    for nom, m in [('imitation_logistique', te.p_imitation >= 0.5), ('outcome_logistique', te.p_outcome >= 0.5),
                   ('intersection', (te.p_imitation >= 0.5) & (te.p_outcome >= 0.5))]:
        lignes.append(economie(te, m.to_numpy(), nom))
    k = int((te.p_outcome >= 0.5).sum()); alea = []
    for _ in range(10): alea.append(economie(te, rng.random(len(te)) < k / len(te), 'x'))
    lignes.append({'selection': 'random_meme_frequence', 'n': k, 'expectancy_par_unite': round(float(np.mean([a['expectancy_par_unite'] for a in alea])), 4),
                   'pf': round(float(np.mean([a['pf'] for a in alea if a['pf']])), 3), 'win_rate_pct': round(float(np.mean([a['win_rate_pct'] for a in alea])), 1),
                   'hard_stops': round(float(np.mean([a['hard_stops'] for a in alea])), 1), 'pire': None, 'stress_slip_0.05_exp': None})
    R = pd.DataFrame(lignes); R.to_csv(O / 'detected_entries_economics.csv', index=False); print(R.to_string())
    te.to_csv(O / 'test_candidates_scored.csv', index=False)
