#!/usr/bin/env python3
"""ETAPE 1b: comptage signaux 15min (bascule annoncee) (aucun resultat de performance)."""
import sys
sys.path.insert(0, 'ci_tools')
import pandas as pd
from ustech_moteur import charger, tf_bars, indicateurs, signaux, executer, O
D = charger()
B = indicateurs(tf_bars(D, "15min"))
resume = {}
for nom, mult in (('V-FICHIER_2.0x', 2.0), ('V-CORRIGEE_1.0x', 1.0)):
    S = signaux(B, 40, mult)
    T = executer(B, D, S)
    par_mois = {}
    if len(S):
        S['mois'] = pd.to_datetime(S['date_et']).dt.strftime('%Y-%m')
        par_mois = S.groupby(['mois', 'side']).size().unstack(fill_value=0).to_dict('index')
    resume[nom] = {'signaux': len(S), 'trades_executes': len(T), 'par_mois': {k: {str(a): int(b) for a, b in v.items()} for k, v in par_mois.items()}}
    print(nom, 'signaux:', len(S), 'trades executes:', len(T), flush=True)
    print(par_mois, flush=True)
(O / 'etape1b_signaux_m15.json').write_text(pd.io.json.dumps if False else __import__('json').dumps(resume, indent=1))
print('ETAPE 1 TERMINEE')
