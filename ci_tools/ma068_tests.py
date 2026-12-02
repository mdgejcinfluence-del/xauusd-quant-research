#!/usr/bin/env python3
"""MA-068 tests obligatoires."""
import hashlib, json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_068'); ok = []
def t(n, c): ok.append((n, bool(c)))
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
R = pd.read_csv(O / 'REPLAY_RESULTS.csv')
t('9 mois x 3 scenarios x 4 politiques', len(R) == 108 and R.mois.nunique() == 9)
INV = pd.concat([pd.read_csv(f) for f in sorted(O.glob('inventory_2026-*.csv'))])
t('perimetre 2026 strict (aucun tick hors 2026 dans les inventaires)', INV.jour.min() >= '2026-01-01' and INV.jour.max() <= '2026-09-30' and int(INV.ticks.sum()) > 30_000_000)
FM = json.loads((O / 'FROZEN_POLICY_MANIFEST.json').read_text())
t('specs gelees intactes (MA-064/065/066/067)', FM['politiques_gelees']['spec_MA064_P0_P3'].startswith('e1c7549e') and h('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').startswith('e1c7549e') and h('docs/checkpoints/MA_065/FROZEN_ALLOCATION_SPEC.json').startswith('1582d972') and h('docs/checkpoints/MA_066/FROZEN_COST_SPEC.json').startswith('170dd6ed') and h('docs/checkpoints/MA_067/FROZEN_PARAMETERS.json').startswith('5434d8e7'))
OV = pd.read_csv(O / 'overlap_stats.csv').set_index('metrique').valeur
t('chevauchement: decalage horaire mesure -3h, corr alignee > 0,5', OV['decalage_horaire_heures (hfm shift)'] == -3 and OV['corr_apres_alignement_horaire'] > 0.5)
C = R[R.scenario == 'central'].groupby('politique').pnl_brut_simule.sum()
t('resultat honnete conserve: cumul janv-sept negatif pour les 4 politiques (Cas C)', bool((C < 0).all()))
t('A5 la moins negative en cumul (Cas B partiel)', C.idxmax() == 'A5')
M = json.loads((O / '2026_DATASET_MANIFEST.json').read_text())
t('manifeste: 9 mois avec empreintes SHA-256 des grilles', len(M['mois']) == 9 and all(len(v['grille_sha256']) == 64 for v in M['mois'].values()))
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('protocoles prospectifs non touches: toujours 0 fichier scelle', (not man.exists()) or sum(1 for _ in open(man)) == 0)
CM = json.loads((O / 'hfm_spread_model.json').read_text())
t('commission/swap toujours inconnus, jamais inventes', CM['commission'] == 'COMMISSION_UNKNOWN' and CM['swap'] == 'SWAP_UNKNOWN')
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
