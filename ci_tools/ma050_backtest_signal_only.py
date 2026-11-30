#!/usr/bin/env python3
"""MA-050: rapport du signal seul (lit CHOIX_DEV et signal_only_results)."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_050')
R = pd.read_csv(O / 'signal_only_results.csv'); choix = json.loads((O / 'CHOIX_DEV.json').read_text())
lignes = []
for fam, c in choix.items():
    v = R[(R.famille == fam) & (R.tp == c['tp']) & (R.sl == c['sl']) & (R.timeout_min == c['timeout_min'])].iloc[0]
    passe = (v.valid_profit_factor or 0) > 1.10 and v.valid_expectancy > 0 and (v.valid_concentration_jour_max_pct or 100) <= 40 and v.valid_trades >= 30
    lignes.append({'famille': fam, **c, 'valid_PF': v.valid_profit_factor, 'valid_expectancy': v.valid_expectancy,
                   'valid_trades': v.valid_trades, 'valid_concentration_pct': v.valid_concentration_jour_max_pct, 'passe_couche_B': bool(passe)})
D = pd.DataFrame(lignes); D.to_csv(O / 'SIGNAL_VERDICT.csv', index=False); print(D.to_string())
