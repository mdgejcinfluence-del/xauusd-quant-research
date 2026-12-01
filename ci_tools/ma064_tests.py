#!/usr/bin/env python3
"""MA-064 tests obligatoires."""
import hashlib, json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_064'); ok = []
def t(n, c): ok.append((n, bool(c)))
R = pd.read_csv(O / 'sequential_portfolio_results.csv', index_col=0)
iso = pd.read_csv('docs/checkpoints/MA_063/adaptive_management_results.csv').set_index('politique')
t('equivalence sequentiel/isole P0 (=A reference MA-063, aucun capital fictif documente)', abs(R.loc['P0', 'pnl_total'] - iso.loc['A_reference', 'somme']) < 0.01)
t('equivalence sequentiel/isole P1 (=E MA-063)', abs(R.loc['P1', 'pnl_total'] - iso.loc['E_combinee', 'somme']) < 0.01)
t('Q1: P1 > P0 en portefeuille sequentiel (novembre deja lu)', R.loc['P1', 'pnl_total'] > R.loc['P0', 'pnl_total'])
t('Q2: hard stop 50 seul (P2) degrade P0 sur cet univers: transfert, pas robustesse', R.loc['P2', 'pnl_total'] < R.loc['P0', 'pnl_total'] and R.loc['P2', 'max_dd_equity'] < R.loc['P0', 'max_dd_equity'])
t('Q3: P3 < P1 (la combinaison n ajoute rien ici)', R.loc['P3', 'pnl_total'] < R.loc['P1', 'pnl_total'])
spec = json.loads((O / 'FROZEN_POLICY_SPEC.json').read_text())
h = hashlib.sha256((O / 'FROZEN_POLICY_SPEC.json').read_bytes()).hexdigest()
t('spec figee: hash conforme au preenregistrement', h == 'e1c7549ed9c9bc48fb564b37a60e0882669b9a24b7c55c84a110bbf38c174f3f')
t('simultaneite reellement mesuree (paniers simultanes > 1)', R.loc['P0', 'max_paniers_simultanes'] > 1)
man = pathlib.Path('docs/checkpoints/MA_062/sealed_manifest.jsonl')
t('donnees prospectives: 0 fichier scelle (rien consulte ni fabrique)', (not man.exists()) or sum(1 for _ in open(man)) == 0)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
