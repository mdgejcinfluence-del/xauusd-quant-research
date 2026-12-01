#!/usr/bin/env python3
"""MA-060 Axe C/D: reexamen du selecteur MA-059 SANS modifier ses
parametres (probabilites deja produites). Six politiques, PnL
TOTAL convention MA-054, sensibilite aux seuils, stress slippage,
concentration par jour, bootstrap de l'expectancy."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_060'); O.mkdir(parents=True, exist_ok=True)
T = pd.read_csv('docs/checkpoints/MA_059/test_candidates_scored.csv', parse_dates=['ts_candidate'])
T['pnl_total'] = T.engine_pnl_par_unite * T.engine_depth * 0.01
T['pnl_stress'] = T.pnl_total - 0.10 * T.engine_depth * 0.01
T['jour'] = T.ts_candidate.dt.date.astype(str)
def bilan(nom, d):
    if not len(d): return {'politique': nom, 'n': 0}
    p = d.pnl_total; rng = np.random.default_rng(0)
    boots = [rng.choice(p, len(p), replace=True).mean() for _ in range(500)] if len(p) > 2 else [p.mean()]
    parjour = d.groupby('jour').pnl_total.mean()
    return {'politique': nom, 'n': int(len(d)), 'acceptation_pct': round(len(d) / len(T) * 100, 1),
            'expectancy_totale': round(float(p.mean()), 4), 'ic95_bas': round(float(np.quantile(boots, .025)), 4),
            'ic95_haut': round(float(np.quantile(boots, .975)), 4), 'somme_totale': round(float(p.sum()), 2),
            'expectancy_stress_slip': round(float(d.pnl_stress.mean()), 4),
            'hard_stops': int((d.engine_motif == 'HARD_STOP').sum()), 'taux_hard_stop_pct': round(float((d.engine_motif == 'HARD_STOP').mean() * 100), 2),
            'jours_positifs_pct': round(float((parjour > 0).mean() * 100), 1), 'part_meilleur_jour_pct': round(float(parjour.max() / parjour.sum() * 100), 1) if parjour.sum() > 0 else None}
lignes = []
for seuil in (0.5,):
    pols = {'modele1_imitation': T.p_imitation >= seuil, 'modele2_outcome': T.p_outcome >= seuil,
            'intersection': (T.p_imitation >= seuil) & (T.p_outcome >= seuil), 'union': (T.p_imitation >= seuil) | (T.p_outcome >= seuil),
            'sans_selecteur': np.ones(len(T), bool)}
    for nom, m in pols.items(): lignes.append(bilan(f'{nom}@{seuil}', T[np.asarray(m)]))
    k = pols['intersection'].mean(); rng = np.random.default_rng(7)
    alea = [bilan('x', T[rng.random(len(T)) < k]) for _ in range(10)]
    lignes.append({'politique': f'random_meme_taux@{seuil}', 'n': int(k * len(T)),
                   'expectancy_totale': round(float(np.mean([a['expectancy_totale'] for a in alea])), 4),
                   'taux_hard_stop_pct': round(float(np.mean([a['taux_hard_stop_pct'] for a in alea])), 2),
                   'expectancy_stress_slip': round(float(np.mean([a['expectancy_stress_slip'] for a in alea])), 4)})
for seuil in (0.3, 0.7):
    lignes.append(bilan(f'intersection@{seuil}', T[((T.p_imitation >= seuil) & (T.p_outcome >= seuil))]))
R = pd.DataFrame(lignes); R.to_csv(O / 'selector_six_policies.csv', index=False); print(R.to_string())
