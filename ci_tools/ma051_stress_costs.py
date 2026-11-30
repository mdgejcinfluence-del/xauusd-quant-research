#!/usr/bin/env python3
"""MA-051: stress slippage du meilleur candidat dev, en validation."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma051_label_continuation_outcomes import etiqueter, metriques
TMP = pathlib.Path('/tmp/ma051'); O = pathlib.Path('docs/checkpoints/MA_051')
def main():
    choix = json.loads((O / 'CHOIX_DEV.json').read_text())
    if not choix: print('aucun choix'); return
    fam = max(choix, key=lambda k: choix[k]['expectancy']); c = choix[fam]
    G = pd.read_parquet(TMP / 'grid1s.parquet'); E = pd.read_csv(TMP / 'events.csv', parse_dates=['time'])
    res = {}
    for gl in (0.0, 0.05, 0.10):
        P = etiqueter(G, E[E.famille == fam], c['tp'], c['sl'], c['timeout_min'], glissement=gl)
        res[f'slippage_{gl}'] = metriques(P[P.periode == 'valid'])
    (O / 'STRESS.json').write_text(json.dumps({'famille': fam, 'config': c, 'validation': res}, indent=1)); print(res)
if __name__ == '__main__': main()
