#!/usr/bin/env python3
"""MA-071 tests obligatoires."""
import hashlib, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_071'); ok = []
def t(n, c): ok.append((n, bool(c)))
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
F = pd.read_csv(O / 'MA071_MICROSTRUCTURE_FEATURES.csv')
t('fenetres: 85 invisibles + 103 detectables toutes exploitables', len(F[F.label == 'invisible']) == 85 and len(F[F.label == 'detectable']) == 103 and bool(F[F.label != 'temoin'].exploitable.all()))
t('temoins preenregistres >= 1000 exploitables', int((F.label == 'temoin').sum()) >= 1000)
R = pd.read_csv(O / 'MA071_DISCRIMINATION_RESULTS.csv').set_index('experience')
t('E2 prioritaire sous le critere Cas A (0,70): echec mesure', R.loc['E2_invisibles_contre_temoins', 'auc_test'] < 0.70)
t('BUY et SELL sous 0,70 separement', R.loc['E3a_invisibles_BUY_contre_temoins', 'auc_test'] < 0.70 and R.loc['E3b_invisibles_SELL_contre_temoins', 'auc_test'] < 0.70)
t('precision taux de base documentee et faible (<15%)', R.loc['E2_invisibles_contre_temoins', 'precision_taux_base'] < 0.15)
t('spec figee conforme (0d68288c)', h(O / 'FROZEN_MICRO_SPEC.json') == '0d68288c62e783d2be406d0c4c4d75136e948d25cd85d32665de38af779f81d8')
t('protocoles intacts', h('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').startswith('e1c7549e') and h('docs/checkpoints/MA_067/FROZEN_PARAMETERS.json').startswith('5434d8e7'))
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('prospectif toujours 0 scelle', (not man.exists()) or sum(1 for _ in open(man)) == 0)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
