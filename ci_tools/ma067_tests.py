#!/usr/bin/env python3
"""MA-067 tests du protocole (preparation, aucune validation)."""
import hashlib, json, pathlib, subprocess, sys
O = pathlib.Path('docs/checkpoints/MA_067'); ok = []
def t(n, c): ok.append((n, bool(c)))
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
P = json.loads((O / 'FROZEN_PARAMETERS.json').read_text())
t('parametres geles hashes conformes (5434d8e7)', h(O / 'FROZEN_PARAMETERS.json') == '5434d8e756fb60694dbe47e3927dde42da4c160f937cfb46fd4c49cf1a15a7ca')
for cle, (f, attendu) in P['sources'].items(): t(f'source gelee intacte: {cle}', h(f) == attendu)
t('protocole MA-064 distinct et intact', P['sources']['spec_MA064_P0_P3'][1].startswith('e1c7549e'))
t('A4/A5/A6 definies et distinguees', all(k in P['politiques_gelees'] for k in ['A4_reference_historique', 'A5_candidate_allocation_selective', 'A6_candidate_renforcement_conditionnel']))
t('scenarios de friction preenregistres', P['friction_scenarios_usd_par_position'] == [0, 0.005, 0.01, 0.02, 0.05])
t('criteres de retenue incluent le garde-fou f=0,02', any('f=0,02' in c for c in P['criteres_retenue (tous requis)']))
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('aucune donnee scellee: validation impossible et non executee', (not man.exists()) or sum(1 for _ in open(man)) == 0)
r = subprocess.run([sys.executable, 'ci_tools/ma067_prospective_runner.py'], capture_output=True, text=True)
t('garde-fou refuse l execution (manifeste vide)', 'EXECUTION REFUSEE' in r.stdout and 'NON executee' in r.stdout)
t('aucun artefact de resultats prospectifs produit', not list(O.glob('*result*')) and not list(O.glob('*RESULT*')))
for n, rr in ok: print(('PASS' if rr else 'FAIL'), n)
print(f"{sum(rr for _, rr in ok)}/{len(ok)} PASS"); sys.exit(0 if all(rr for _, rr in ok) else 1)
