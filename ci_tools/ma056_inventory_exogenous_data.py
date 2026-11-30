#!/usr/bin/env python3
"""MA-056: inventaire automatique des donnees exogenes du depot
et de leur couverture par rapport aux cycles MA-055 (oct-nov 2026)."""
import json, pathlib
import pandas as pd
BASE = pathlib.Path('reports/meta_alpha/exogenous/data_is')
O = pathlib.Path('docs/checkpoints/MA_056'); O.mkdir(parents=True, exist_ok=True)
CYCLES = pd.read_csv('docs/checkpoints/MA_055/inventory_probe_cycles.csv', parse_dates=['debut'])
lignes = []
for p in sorted(BASE.glob('*.parquet')):
    d = pd.read_parquet(p, columns=None)
    tcol = 'available_at_utc' if 'available_at_utc' in d.columns else 'reference_date'
    s = pd.to_datetime(d[tcol], errors='coerce', utc=True)
    couvre = bool(((s >= CYCLES.debut.min().tz_localize('UTC')) & (s <= CYCLES.debut.max().tz_localize('UTC'))).any()) if s.notna().any() else False
    gran = 'daily_ou_moins (aucune colonne intraday)' if 'value' in d.columns or 'Close' in d.columns else 'evenementiel/hebdo'
    lignes.append({'fichier': p.name, 'serie': p.stem, 'horodatage_dispo': tcol, 'debut': str(s.min()), 'fin': str(s.max()),
                   'granularite': gran, 'couvre_cycles_MA055_oct_nov_2026': couvre})
I = pd.DataFrame(lignes); I.to_csv(O / 'exogenous_inventory_auto.csv', index=False)
print(I[['serie', 'fin', 'couvre_cycles_MA055_oct_nov_2026']].to_string())
print('series couvrant les cycles 2026:', int(I.couvre_cycles_MA055_oct_nov_2026.sum()), '/', len(I))
print('NOTE: packs OOS (2020-2023) et HOLDOUT (>2023) scelles sur Kaggle — non ouverts, conformement au manifeste.')
