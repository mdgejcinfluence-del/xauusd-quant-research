#!/usr/bin/env python3
"""MA-060 Axe A: pour chaque seed, features M1 au moment de
l'entree (passe uniquement) + distance au candidat MA-059 le
plus proche (meme cote). Comparaison couverts (+-60 s) contre
manques, sur periode dev pour la conception, test rapporte a part."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_060'); O.mkdir(parents=True, exist_ok=True)
F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
S = pd.read_csv('docs/checkpoints/MA_059/trader003_seed_entry_labels.csv', parse_dates=['entry_time'])
C = pd.read_csv('docs/checkpoints/MA_059/candidate_entry_universe.csv', parse_dates=['ts_candidate'])
B = pd.read_csv('docs/checkpoints/MA_058/trader003_baskets_normalized.csv', parse_dates=['open_first', 'close_last'])
cols = ['distance_to_ema_20', 'distance_to_ema_60', 'zscore_20', 'zscore_60', 'return_1m', 'return_3m', 'return_5m', 'return_15m',
        'acceleration_3m', 'bars_since_low_20', 'bars_since_high_20', 'bar_range', 'close_location', 'range_5m', 'range_15m']
lignes = []
for _, s in S.iterrows():
    t = s.entry_time.floor('min'); f = F.loc[t] if t in F.index else None
    meme = C[C.side_candidate == s.side]
    dist = (meme.ts_candidate - s.entry_time).dt.total_seconds().abs()
    fam = meme.family.loc[dist.idxmin()] if len(dist) and dist.min() <= 3600 else None
    ligne = {'basket_id': s.basket_id, 'side': s.side, 'flow_id': s.flow_id, 'entry_time': s.entry_time,
             'periode': 'dev' if s.entry_time < pd.Timestamp('2026-11-01') else 'test',
             'dist_candidat_s': float(dist.min()) if len(dist) else None,
             'famille_proche': fam if len(dist) and dist.min() <= 3600 else None,
             'couvert_60s': bool(len(dist) and dist.min() <= 60)}
    if f is not None:
        sens = 1 if s.side == 'buy' else -1
        for c in cols: ligne[c] = float(f[c]) if pd.notna(f[c]) else np.nan
        ligne['dist_ema_oriente'] = ligne['distance_to_ema_20'] * sens
        ligne['ret5_oriente'] = ligne['return_5m'] * sens
        ligne['ret15_oriente'] = ligne['return_15m'] * sens
    lignes.append(ligne)
D = pd.DataFrame(lignes)
# contexte panier precedent (observable de l'historique des positions, pas du marche)
D = D.sort_values('entry_time'); D['minutes_depuis_panier_precedent_meme_flux'] = D.groupby(['flow_id', 'side']).entry_time.diff().dt.total_seconds() / 60
D.to_csv(O / 'seed_coverage_features.csv', index=False)
for per in ('dev', 'test'):
    d = D[D.periode == per]
    print(per, 'seeds:', len(d), '| couverts:', int(d.couvert_60s.sum()), f"({d.couvert_60s.mean()*100:.1f}%)")
A = D.groupby('couvert_60s')[['dist_ema_oriente', 'ret5_oriente', 'ret15_oriente', 'zscore_20', 'acceleration_3m', 'range_5m', 'range_15m', 'bar_range', 'close_location', 'minutes_depuis_panier_precedent_meme_flux']].median(numeric_only=True).round(3)
A.to_csv(O / 'covered_vs_missed_medians.csv'); print(A.to_string())
print('familles des candidats proches des couverts:', D[D.couvert_60s].famille_proche.value_counts().to_dict())
print('distribution dist_candidat des manques (s):', D[~D.couvert_60s].dist_candidat_s.describe().round(0).to_dict())
