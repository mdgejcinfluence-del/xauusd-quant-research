#!/usr/bin/env python3
"""MA-054: backtest politique x univers (grille 5 s), resultats par periode."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma054_inventory_policy_engine import simuler, metriques_cycles
from ma054_build_seed_entry_universes import construire_univers
TMP54 = pathlib.Path('/tmp/ma054'); O = pathlib.Path('docs/checkpoints/MA_054'); O.mkdir(parents=True, exist_ok=True)
def main():
    G1 = pd.read_parquet('/tmp/ma050/grid1s.parquet')
    G = G1.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    G.to_parquet(TMP54 / 'grid5s.parquet'); print('grille 5s:', len(G))
    univers = construire_univers(G)
    lignes = []; cycles_tous = []
    for nom, seeds in univers.items():
        for pol in (['P1_iroharo_like', 'P5_no_add'] if not nom.startswith('S0') else ['P1_iroharo_like']):
            C, ign = simuler(G, seeds, pol)
            if not len(C): continue
            C['univers'] = nom; C['politique'] = pol; cycles_tous.append(C)
            for periode in ('dev', 'valid'):
                m = metriques_cycles(C[C.periode == periode]); m.update({'univers': nom, 'politique': pol, 'periode': periode, 'seeds_ignores': ign})
                lignes.append(m); print(m)
    R = pd.DataFrame(lignes); R.to_csv(O / 'inventory_backtest_results.csv', index=False)
    pd.concat(cycles_tous).to_csv(O / 'inventory_cycles.csv', index=False)
if __name__ == '__main__': main()
