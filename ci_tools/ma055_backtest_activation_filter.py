#!/usr/bin/env python3
"""MA-055: comparaison economique sur jours de validation (jamais
utilises pour les seuils): always-on contre filtres et random."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma054_inventory_policy_engine import metriques_cycles
O = pathlib.Path('docs/checkpoints/MA_055')
C = pd.read_csv(O / 'inventory_probe_cycles.csv')
S = json.loads((O / 'FILTRE_SEUILS.json').read_text()); seuils = S['seuils']
V = C[~C.jour.isin(S['jours_design'])]
def appliquer(nom, df):
    if nom == 'always_on': return df
    m = pd.Series(True, index=df.index)
    if nom in ('trend_only', 'combine'): m &= df.directional_efficiency_60m <= seuils['efficiency60_max']
    if nom in ('volatility_only', 'combine'): m &= df.vol_percentile_expanding.between(seuils['vol_pct_min'], seuils['vol_pct_max'])
    if nom in ('session_only', 'combine'): m &= df.hour.isin(seuils['heures_session'])
    return df[m]
lignes = []
for nom in ['always_on', 'trend_only', 'volatility_only', 'session_only', 'combine']:
    sous = appliquer(nom, V); mt = metriques_cycles(sous)
    lignes.append({'filtre': nom, 'cycles': len(sous), 'activite_pct': round(len(sous) / len(V) * 100, 1), **mt})
taux = len(appliquer('combine', V)) / len(V)
rng = np.random.default_rng(5); alea = []
for k in range(10):
    sous = V[rng.random(len(V)) < taux]; alea.append(metriques_cycles(sous))
lignes.append({'filtre': 'random_meme_frequence', 'cycles': int(np.mean([a['cycles'] for a in alea])),
               'activite_pct': round(taux * 100, 1),
               'cycle_expectancy': round(float(np.mean([a['cycle_expectancy'] for a in alea])), 3),
               'profit_factor': round(float(np.mean([a['profit_factor'] for a in alea])), 3),
               'max_floating_dd_usd': round(float(np.mean([a['max_floating_dd_usd'] for a in alea])), 2),
               'hard_stops': round(float(np.mean([a['hard_stops'] for a in alea])), 1)})
R = pd.DataFrame(lignes); R.to_csv(O / 'activation_filter_results.csv', index=False); print(R.to_string())
