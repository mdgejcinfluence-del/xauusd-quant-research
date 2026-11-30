#!/usr/bin/env python3
"""MA-055: filtres candidats simples, seuils figes sur les jours de
design (60% chronologiques). Aucun seuil lu sur la validation."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_055')
C = pd.read_csv(O / 'inventory_probe_cycles.csv')
jours = sorted(C.jour.unique()); design = jours[:int(len(jours) * 0.6)]
D = C[C.jour.isin(design)]
seuils = {'efficiency60_max': float(D.directional_efficiency_60m.quantile(0.75)),
          'vol_pct_min': 0.2, 'vol_pct_max': 0.9,
          'heures_session': [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]}
(O / 'FILTRE_SEUILS.json').write_text(json.dumps({'jours_design': design, 'seuils': seuils}, indent=1))
pd.DataFrame([{'filtre': 'always_on', 'regle': 'aucun filtre'},
              {'filtre': 'trend_only', 'regle': f"DO_NOT_ACTIVATE si efficiency60 > {seuils['efficiency60_max']:.2f} (q75 design)"},
              {'filtre': 'volatility_only', 'regle': 'ACTIVATE si percentile vol expansif dans [0,2 ; 0,9]'},
              {'filtre': 'session_only', 'regle': 'ACTIVATE 07h-17h UTC proxy'},
              {'filtre': 'combine', 'regle': 'trend_only ET volatility_only ET session_only'},
              {'filtre': 'random_meme_frequence', 'regle': 'activation aleatoire au taux du filtre combine (10 graines)'}]).to_csv(O / 'regime_filter_candidates.csv', index=False)
print(seuils, '| jours design:', len(design), '| validation:', len(jours) - len(design))
