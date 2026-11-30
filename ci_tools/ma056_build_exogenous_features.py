#!/usr/bin/env python3
"""MA-056: construit le dataset cycles + colonnes exogenes.
Les colonnes sont creees selon le registre, remplies NaN avec
drapeau de disponibilite: aucune donnee inventee, aucune jointure
sur des dates absentes."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_056')
C = pd.read_csv('docs/checkpoints/MA_055/inventory_probe_cycles.csv')
FEATS = ['dxy_return_5m', 'dxy_return_15m', 'dxy_return_60m', 'us10y_change_5m', 'us10y_change_15m', 'us10y_change_60m',
         'usdjpy_return_5m', 'usdjpy_return_15m', 'usdjpy_return_60m', 'spx_return_5m', 'spx_return_15m', 'spx_return_60m',
         'vix_change_60m', 'xau_dxy_divergence_60m', 'xau_yields_divergence_60m', 'intermarket_confirmation_score',
         'risk_sentiment_score', 'minutes_to_high_impact_event', 'minutes_since_high_impact_event', 'macro_event_proximity']
for f in FEATS: C[f] = pd.NA
C['exogenous_available'] = False
C.to_csv(O / 'cycle_dataset_with_exogenous_features.csv', index=False)
pd.DataFrame([{'feature': f, 'source_requise': 'intraday horodate (bid/ask ou last) aligne UTC', 'disponible_depot': False,
               'couverture_cycles_2026_pct': 0.0} for f in FEATS]).to_csv(O / 'exogenous_feature_registry.csv', index=False)
print('cycles:', len(C), '| couverture exogene: 0% (colonnes presentes, valeurs absentes, drapeau explicite)')
