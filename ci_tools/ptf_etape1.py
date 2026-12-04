#!/usr/bin/env python3
"""ETAPE 1: resultats par marche x regle (couts 2x)."""
import json, sys
sys.path.insert(0, 'ci_tools')
import pandas as pd
from ptf_moteur import charger_marches, prep, sleeve_A, sleeve_B, sleeve_C, mesures_sleeve, O
M = {k: prep(D) for k, D in charger_marches().items()}
res = {}; sleeves = {}
for nom, D in M.items():
    sleeves[(nom, 'A')] = sleeve_A(D, long_short=(nom == 'USDJPY'))
    sleeves[(nom, 'B')] = sleeve_B(D)
    sleeves[(nom, 'C')] = sleeve_C(D)
    for regle in ('A', 'B', 'C'):
        m = mesures_sleeve(sleeves[(nom, regle)])
        res[f'{nom}_{regle}'] = m
        print(nom, regle, 'CAGR%', m.get('cagr_pct'), 'tot%', m.get('rendement_total_pct'), 'DD%', m.get('dd_max_pct'), 'PF', m.get('pf_episodes'), 'episodes', m.get('n_episodes'), flush=True)
(O / 'ptf_etape1.json').write_text(json.dumps(res, indent=1, default=str))
pd.to_pickle(sleeves, O / 'ptf_sleeves.pkl')
print('ETAPE 1 TERMINEE')
