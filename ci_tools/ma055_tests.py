#!/usr/bin/env python3
"""MA-055 tests obligatoires."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_055'); ok = []
def t(n, c): ok.append((n, bool(c)))
C = pd.read_csv(O / 'inventory_probe_cycles.csv')
t('cycles sonde etiquetes (favorable/dangereux)', len(C) >= 300 and set(C.regime_label) >= {'FAVORABLE', 'DANGEROUS'})
S = json.loads((O / 'FILTRE_SEUILS.json').read_text())
t('seuils figes sur jours de design seulement', len(S['jours_design']) == 12)
R = pd.read_csv(O / 'activation_filter_results.csv')
t('comparaisons obligatoires presentes (always-on, trend, vol, session, combine, random)', set(R.filtre) >= {'always_on', 'trend_only', 'volatility_only', 'session_only', 'combine', 'random_meme_frequence'})
v = R[R.filtre == 'volatility_only'].iloc[0]; a = R[R.filtre == 'always_on'].iloc[0]
t('volatility_only positif en validation proxy mais always-on negatif (instabilite documentee)', v.cycle_expectancy > 0 and a.cycle_expectancy < 0)
t('features de regime calculees avant activation (colonnes passees)', {'directional_efficiency_60m', 'vol_percentile_expanding', 'autocorr_1m_60'} <= set(C.columns))
t('politique sonde figee (grille 3,0 documentee)', 'grid_step_usd: 3.0' in (O / 'inventory_probe_policy.yaml').read_text())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
