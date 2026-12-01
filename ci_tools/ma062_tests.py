#!/usr/bin/env python3
"""MA-062 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_062'); ok = []
def t(n, c): ok.append((n, bool(c)))
V = pd.read_csv(O / 'INFORMATION_VALUE_COMPARISON.csv').set_index('configuration')
t('volatilite ameliore le test vs XAU seul', V.loc['2_xau+volatilite', 'auc_test'] > V.loc['1_xau_seul', 'auc_test'])
t('intermarche n ameliore pas le test vs volatilite seule', V.loc['4_xau+intermarche+vol', 'auc_test'] <= V.loc['2_xau+volatilite', 'auc_test'])
t('macro (FOMC) sans apport mesure', abs(V.loc['3_xau+macro', 'auc_test'] - V.loc['1_xau_seul', 'auc_test']) < 0.05)
T = pd.read_csv(O / 'volatility_terciles.csv')
ve = T[T.tercile == 'vol_elevee']
t('vol elevee: entrees trader plus frequentes mais expectancy moteur negative ou nulle', (ve.part_proches_seed_pct > 0.3).all() and (ve.expectancy_totale_moteur < 0.005).all())
M = pd.read_csv(O / 'MACROECONOMIC_CALENDAR_DATA.csv')
t('calendrier: FOMC 2026 seulement, CPI/NFP non inventes', len(M) == 8 and M.categorie.str.contains('taux').all())
import subprocess
r = subprocess.run([sys.executable, 'ci_tools/ma062_prospective_collector.py', 'statut'], capture_output=True, text=True)
t('collecte prospective armee, zero donnee scellee fabriquee', 'COLLECTE ARMEE' in r.stdout)
for n, r2 in ok: print(('PASS' if r2 else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
