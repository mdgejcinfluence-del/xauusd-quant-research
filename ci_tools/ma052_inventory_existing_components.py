#!/usr/bin/env python3
"""MA-052: inventaire verifiable des composants (lecture seule)."""
import csv, json, pathlib
R = {'scripts_ci_tools': len(list(pathlib.Path('ci_tools').glob('*.py'))),
     'workflows': len(list(pathlib.Path('.github/workflows').glob('*.yml'))),
     'checkpoints': sorted(p.name for p in pathlib.Path('docs/checkpoints').glob('MA_0*'))}
def existe(mot, glob='ci_tools/*.py'):
    return [p.name for p in pathlib.Path('.').glob(glob) if mot in p.read_text(errors='ignore').lower()]
R['purged_ou_embargo_mentionnes'] = existe('purge')
R['implementations_PBO_DSR'] = existe('deflated sharpe') + existe('probabilistic sharpe')
R['meta_labeling'] = existe('meta-label') + existe('meta_label')
R['configurations_MA050'] = sum(1 for _ in open('docs/checkpoints/MA_050/signal_only_results.csv')) - 1
R['configurations_MA051'] = sum(1 for _ in open('docs/checkpoints/MA_051/signal_only_continuation_results.csv')) - 1
pathlib.Path('docs/checkpoints/MA_052/INVENTORY.json').write_text(json.dumps(R, indent=1, ensure_ascii=False))
print(json.dumps(R, indent=1, ensure_ascii=False)[:800])
