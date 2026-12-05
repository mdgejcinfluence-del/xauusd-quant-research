#!/usr/bin/env python3
"""Schema C - re-mesure des faux positifs par permutation AVANT telechargement.
Panels synthetiques nuls (marches correlees rho~0,25, derives nulles), bibliotheque
de l'outil appliquee telle quelle. Compteur bac a sable."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from scipy import stats
from edge_finder import signals as S, evaluator as E, multiplicity as M

tmp = Path(tempfile.mkdtemp()) / 'c.json'; tmp.write_text(json.dumps({'tests_consommes': 127, 'journal': []}))
M.COMPTEUR_PATH = tmp
ALPHA_MAIN = 0.05 / 128; ALPHA_SEC = 0.05 / 129
rng = np.random.default_rng(99)
N_MARCHE, N_JOURS, REPS = 10, 3750, 300

def verdict_panel(series_par_marche, alpha):
    P = pd.concat(series_par_marche, axis=1).fillna(0.0)
    panel = P.mean(axis=1)
    if panel.std() == 0: return False
    t, p = stats.ttest_1samp(panel, 0.0, alternative='greater')
    return bool(panel.mean() > 0 and p < alpha)

compte = {'main_survit': 0, 'secondaire_survit': 0, 'detail_au_moins_une_decouverte': 0}
for rep in range(REPS):
    facteur = rng.normal(0, 0.01, N_JOURS)
    marches = []
    for m in range(N_MARCHE):
        idio = rng.normal(0, 0.01, N_JOURS)
        rets = 0.5 * facteur + np.sqrt(1 - 0.25) * idio  # rho ~ 0,25
        marches.append(pd.DataFrame({'c': 100 * np.exp(np.cumsum(rets))}))
    r_main, r_sec, p_detail = [], [], []
    for d in marches:
        pos_t = S.obtenir('MOM_TSMOM252')['gen'](d)
        r_main.append(E.rendements_positions(d.c, pos_t, 2.0))
        pos_r = S.obtenir('REV_RSI2_TEND')['gen'](d)
        r_sec.append(E.rendements_positions(d.c, pos_r, 2.0))
        for serie in (r_main[-1], r_sec[-1]):
            s = serie.dropna()
            if len(s) > 30 and s.std() > 0: p_detail.append(float(stats.ttest_1samp(s, 0.0, alternative='greater')[1]))
    if verdict_panel(r_main, ALPHA_MAIN): compte['main_survit'] += 1
    if verdict_panel(r_sec, ALPHA_SEC): compte['secondaire_survit'] += 1
    if len(p_detail) and M.benjamini_hochberg(p_detail, 0.05).any(): compte['detail_au_moins_une_decouverte'] += 1
    if rep % 100 == 0: print('rep', rep, compte, flush=True)

def taux(k): return round(k / REPS * 100, 2)
out = {'schema': 'C', 'repetitions': REPS, 'marches_panel': N_MARCHE, 'jours': N_JOURS,
       'alpha_main': ALPHA_MAIN, 'alpha_secondaire': ALPHA_SEC,
       'faux_positifs_question_principale_pct': taux(compte['main_survit']),
       'faux_positifs_secondaire_pct': taux(compte['secondaire_survit']),
       'detail_FDR_au_moins_une_decouverte_pct (exploratoire, hors erreur famille)': taux(compte['detail_au_moins_une_decouverte']),
       'criteres': 'question principale <= 5% exigee pour continuer'}
print(json.dumps(out, indent=1))
Path('docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/fp_schema_C.json').write_text(json.dumps(out, indent=1))
