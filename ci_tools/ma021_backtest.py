#!/usr/bin/env python3
"""MA-021 (CI): backtest V1 gele (seq572) sur les barres M1 certifiees
janv-fev 2026 produites par ma021_kaggle_audit.py. Aucun parametre change:
importe simulate/resume du script original du backtest."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from final_backtest_2026_ci import simulate, resume

OUT = pathlib.Path('docs/checkpoints/MA_021')

def main():
    bars = pd.read_parquet('/tmp/bars_2026_cert.parquet')
    cov = json.loads((OUT / 'COVERAGE_2026_SUMMARY.json').read_text())
    resultats = []
    for sc in ('A', 'B', 'C', 'D'):
        p = simulate(bars, sc)
        r = resume(sc, p); resultats.append(r)
        d = OUT / f'BACKTEST_{sc}_2026'; d.mkdir(exist_ok=True)
        pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in p]).to_csv(d / 'PANIERS.csv', index=False)
        (d / 'SUMMARY.json').write_text(json.dumps(r, indent=1, ensure_ascii=False))
        print(sc, json.dumps(r, ensure_ascii=False), flush=True)
    (OUT / 'BACKTEST_CERTIFIED_SUMMARY.json').write_text(json.dumps({'couverture': cov, 'scenarios': resultats}, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
