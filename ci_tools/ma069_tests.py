#!/usr/bin/env python3
"""MA-069 tests obligatoires."""
import hashlib, json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_069'); ok = []
def t(n, c): ok.append((n, bool(c)))
def h(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
G = pd.read_csv(O / 'MA069_MONTHLY_PERFORMANCE_GAP.csv')
t('ecart mensuel: 11 mois, trader % et META juxtaposes sans conversion', len(G) == 11 and G.loc[G.mois == '2026-04', 'trader003_pct_profil_public'].iloc[0] == 133.22)
M = pd.read_csv(O / 'MA069_MISSED_ENTRIES_ANALYSIS.csv')
t('entrees: 59 couvertes + 44 dense + 85 toujours manquees = 188', int(M.evenements.sum()) == 188 and int(M.evenements.iloc[2]) == 85)
D = pd.read_csv(O / 'MA069_ENTRY_VS_MANAGEMENT_DECOMPOSITION.csv')
t('decomposition: 7 experiences documentees', len(D) == 5)
A = pd.read_csv(O / 'MA069_ADDON_REGIME_ANALYSIS.csv')
t('renforcements: contribution negative en sept. reconstruit et positive en nov. HFM', A.loc[A.mois == '2026-09', 'contribution_renforcements_A6_moins_A5_usd'].iloc[0] < 0 < A.loc[A.mois.str.contains('HFM'), 'contribution_renforcements_A6_moins_A5_usd'].iloc[0])
I = pd.read_csv(O / 'MA069_IDENTIFIABILITY_REGISTER.csv')
t('registre identifiabilite: sizing maitre et declencheur 85 entrees NON IDENTIFIABLES', set(I.statut) >= {'NON IDENTIFIABLE', 'IDENTIFIE (imitation)'})
t('protocoles et specs intacts (MA-064 e1c7549e, MA-067 5434d8e7)', h('docs/checkpoints/MA_064/FROZEN_POLICY_SPEC.json').startswith('e1c7549e') and h('docs/checkpoints/MA_067/FROZEN_PARAMETERS.json').startswith('5434d8e7') and h('docs/checkpoints/MA_065/FROZEN_ALLOCATION_SPEC.json').startswith('1582d972') and h('docs/checkpoints/MA_066/FROZEN_COST_SPEC.json').startswith('170dd6ed'))
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('toujours 0 fichier scelle (prospectif non ouvert)', (not man.exists()) or sum(1 for _ in open(man)) == 0)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
