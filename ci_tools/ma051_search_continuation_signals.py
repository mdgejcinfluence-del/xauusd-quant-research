#!/usr/bin/env python3
"""MA-051: recherche bornee sur developpement, validation lue ensuite."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma051_label_continuation_outcomes import etiqueter, metriques
TMP = pathlib.Path('/tmp/ma051'); O = pathlib.Path('docs/checkpoints/MA_051')
def main():
    G = pd.read_parquet(TMP / 'grid1s.parquet'); E = pd.read_csv(TMP / 'events.csv', parse_dates=['time'])
    resultats = []; choix = {}
    for fam in ['C1', 'C2', 'C3', 'C4']:
        ev = E[E.famille == fam]; meilleur = None
        for tp in (0.8, 1.2, 1.6, 2.0, 3.0):
            for sl in (0.8, 1.2, 1.6, 2.0, 3.0):
                for to in (5, 15):
                    P = etiqueter(G, ev, tp, sl, to); m = metriques(P[P.periode == 'dev'])
                    m.update({'famille': fam, 'tp': tp, 'sl': sl, 'timeout_min': to})
                    mv = metriques(P[P.periode == 'valid']); m.update({f'valid_{k}': v for k, v in mv.items()})
                    resultats.append(m)
                    if m['trades'] >= 100 and (meilleur is None or m['expectancy'] > meilleur['expectancy']): meilleur = m
        if meilleur: choix[fam] = {k: meilleur[k] for k in ('tp', 'sl', 'timeout_min', 'expectancy', 'profit_factor', 'trades')}
    R = pd.DataFrame(resultats); R.to_csv(O / 'signal_only_continuation_results.csv', index=False)
    (O / 'CHOIX_DEV.json').write_text(json.dumps(choix, indent=1))
    for fam, c in choix.items():
        v = R[(R.famille == fam) & (R.tp == c['tp']) & (R.sl == c['sl']) & (R.timeout_min == c['timeout_min'])].iloc[0]
        print(fam, 'choix dev:', c, '| VALIDATION PF', v.valid_profit_factor, 'exp', v.valid_expectancy, 'trades', v.valid_trades, 'conc%', v.valid_concentration_jour_max_pct)
if __name__ == '__main__': main()
