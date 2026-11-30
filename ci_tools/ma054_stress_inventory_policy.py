#!/usr/bin/env python3
"""MA-054: stress slippage/spread sur S4 x P1 (politique figee)."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma054_inventory_policy_engine import simuler, metriques_cycles
TMP54 = pathlib.Path('/tmp/ma054'); O = pathlib.Path('docs/checkpoints/MA_054')
def main():
    G = pd.read_parquet(TMP54 / 'grid5s.parquet'); S4 = pd.read_csv(TMP54 / 'S4_signaux_rejetes.csv', parse_dates=['time'])
    res = {}
    for nom, kw in [('base', {}), ('slippage_0.05', {'glissement': 0.05}), ('slippage_0.10', {'glissement': 0.10}),
                    ('spread_x1.25', {'spread_choc': 1.25}), ('spread_x1.50', {'spread_choc': 1.5})]:
        C, _ = simuler(G, S4, 'P1_iroharo_like', **kw)
        res[nom] = {'dev': metriques_cycles(C[C.periode == 'dev']), 'valid': metriques_cycles(C[C.periode == 'valid'])}
        print(nom, res[nom])
    (O / 'STRESS.json').write_text(json.dumps(res, indent=1, default=str))
if __name__ == '__main__': main()
