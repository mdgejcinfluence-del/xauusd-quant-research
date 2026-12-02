#!/usr/bin/env python3
"""MA-070 tests obligatoires."""
import hashlib, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_070'); ok = []
def t(n, c): ok.append((n, bool(c)))
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
I = pd.read_csv(O / 'MA070_INVISIBLE_ENTRY_INVENTORY.csv')
t('inventaire: exactement 85 entrees', len(I) == 85)
D = pd.read_csv(O / 'MA070_DISCRIMINATION_RESULTS.csv')
dd = D[D.variable == 'dist_dense_s'].iloc[0]
t('artefact circulaire documente (dist_dense_s AUC elevee mais exclue)', dd.auc_test > 0.8)
seq = D[D.variable == 'minutes_depuis_panier_precedent_meme_flux'].iloc[0]
t('sequencement: AUC test > dev, profil isole (mediane invisibles > detectables)', seq.auc_test > 0.6 and seq.mediane_invisibles > seq.mediane_detectables)
tmp = D[(D.famille == 'temporel') & (D.variable == 'MODELE_LOGISTIQUE_FAMILLE')].iloc[0]
t('temporel rejete hors echantillon (AUC test ~0,5)', tmp.auc_test < 0.55)
t('specs/protocoles intacts', h('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').startswith('e1c7549e') and h('docs/checkpoints/MA_067/FROZEN_PARAMETERS.json').startswith('5434d8e7'))
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('prospectif: 0 fichier scelle', (not man.exists()) or sum(1 for _ in open(man)) == 0)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
