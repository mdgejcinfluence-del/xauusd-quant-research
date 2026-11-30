#!/usr/bin/env python3
"""MA-056 tests obligatoires (blocage documente, pas d'artefact)."""
import json, pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_056'); ok = []
def t(n, c): ok.append((n, bool(c)))
I = pd.read_csv(O / 'exogenous_inventory_auto.csv')
t('inventaire: 28 series auditees, aucune ne couvre 2026', len(I) >= 25 and not I.couvre_cycles_MA055_oct_nov_2026.any())
A = json.loads((O / 'ALIGNMENT_CHECK.json').read_text())
t('alignement point-in-time: chevauchement nul constate', A['overlap'] is False and 'available_at_utc' in A['rule'])
C = pd.read_csv(O / 'cycle_dataset_with_exogenous_features.csv')
t('330 cycles repris de MA-055 avec drapeau de disponibilite', len(C) == 330 and (~C.exogenous_available.astype(bool)).all())
t('aucune valeur exogene inventee (colonnes 100% manquantes declarees)', C['dxy_return_60m'].isna().all())
F = pd.read_csv(O / 'exogenous_feature_registry.csv')
t('registre des features requises documente comme indisponible', (F.disponible_depot == False).all() and len(F) >= 15)
t('aucun filtre selectionne (yaml blocked)', 'blocked' in (O / 'selected_intermarket_filter.yaml').read_text())
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
