#!/usr/bin/env python3
"""MA-050: recherche sobre sur DEVELOPPEMENT uniquement (grille
TP/SL/timeout bornee), choix par expectancy dev avec penalite de
simplicite (moins de trades extremes ecartes), puis lecture unique
de la validation. Aucun parametre ajuste sur validation."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma050_label_signal_outcomes import etiqueter, metriques
TMP = pathlib.Path('/tmp/ma050'); O = pathlib.Path('docs/checkpoints/MA_050')
def main():
    G = pd.read_parquet(TMP / 'grid1s.parquet'); E = pd.read_csv(TMP / 'events.csv', parse_dates=['time'])
    q20, q90 = E[(E.famille == 'S1') & (E.time < '2026-11-01')].range15.quantile([0.2, 0.9])
    resultats = []; choix = {}
    for fam in ['S1', 'S2', 'S3']:
        ev = E[E.famille == fam]
        if fam == 'S2': ev = ev[(ev.range15 >= q20) & (ev.range15 <= q90)]
        meilleur = None
        for tp in (0.8, 1.2, 1.6, 2.0):
            for sl in (1.2, 1.8, 2.5, 3.5):
                for to in (5, 15):
                    P = etiqueter(G, ev, tp, sl, to)
                    m = metriques(P[P.periode == 'dev'])
                    m.update({'famille': fam, 'tp': tp, 'sl': sl, 'timeout_min': to})
                    mv = metriques(P[P.periode == 'valid']); m.update({f'valid_{k}': v for k, v in mv.items()})
                    resultats.append(m)
                    if m['trades'] >= 100 and (meilleur is None or m['expectancy'] > meilleur['expectancy']): meilleur = m
        if meilleur: choix[fam] = {k: meilleur[k] for k in ('tp', 'sl', 'timeout_min', 'expectancy', 'profit_factor', 'trades')}
    R = pd.DataFrame(resultats); R.to_csv(O / 'signal_only_results.csv', index=False)
    (O / 'CHOIX_DEV.json').write_text(json.dumps(choix, indent=1))
    for fam, c in choix.items():
        v = R[(R.famille == fam) & (R.tp == c['tp']) & (R.sl == c['sl']) & (R.timeout_min == c['timeout_min'])].iloc[0]
        print(fam, 'choix dev:', c, '| VALIDATION: PF', v.valid_profit_factor, 'exp', v.valid_expectancy, 'trades', v.valid_trades, 'concentration%', v.valid_concentration_jour_max_pct)
if __name__ == '__main__': main()
