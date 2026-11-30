#!/usr/bin/env python3
"""MA-054: simulation de capital sequentielle (cycles en ordre
chronologique, lot 0,01) et proxy de ruine par bootstrap de cycles."""
import json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_054')
def main():
    C = pd.read_csv(O / 'inventory_cycles.csv', parse_dates=['debut'])
    res = {}
    for (uni, pol), g in C.groupby(['univers', 'politique']):
        if uni != 'S4_signaux_rejetes' or pol != 'P1_iroharo_like': continue
        pnl = np.sort(g.debut.values.argsort().argsort())  # placeholder ordre
        pnl = g.sort_values('debut').pnl_usd_lot001.to_numpy()
        for cap in (1000, 5000, 10000, 20000):
            eq = cap + np.cumsum(pnl); dd = float((np.maximum.accumulate(eq) - eq).max())
            rng = np.random.default_rng(3); ruines = 0
            for _ in range(2000):
                e = cap + np.cumsum(rng.choice(pnl, len(pnl), replace=True))
                if e.min() < cap * 0.5: ruines += 1
            res[f'capital_{cap}'] = {'dd_max_usd_lot001': round(dd, 2), 'dd_pct': round(dd / cap * 100, 3),
                                     'proxy_risque_perte_50pct_bootstrap_pct': round(ruines / 20, 1),
                                     'max_floating_dd_usd': round(float(g.max_floating_dd_usd.min()), 2)}
    (O / 'CAPITAL_SIM.json').write_text(json.dumps(res, indent=1)); print(res)
if __name__ == '__main__': main()
