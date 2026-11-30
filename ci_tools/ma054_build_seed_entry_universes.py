#!/usr/bin/env python3
"""MA-054: univers d'entrees initiales S0-S5 (graines fixes).
S4 = signaux rejetes MA-050 (S1) + MA-051 (C1) regeneres par leurs
propres generateurs; S2 = S4 inverse; S1 = cote randomise aux temps
S4; S3 = excursions M1 (contraire); S0 = horloge aleatoire (10
seeds); S5 = aleatoire apparie aux heures de S4."""
import pathlib
import numpy as np, pandas as pd
TMP54 = pathlib.Path('/tmp/ma054'); TMP54.mkdir(exist_ok=True)

def construire_univers(G):
    E50 = pd.read_csv('/tmp/ma050/events.csv', parse_dates=['time'])
    E51 = pd.read_csv('/tmp/ma051/events.csv', parse_dates=['time'])
    S4 = pd.concat([E50[E50.famille == 'S1'][['time', 'side']], E51[E51.famille == 'C1'][['time', 'side']]]).sort_values('time')
    S4 = S4[(S4.time.dt.hour >= 4) & (S4.time.dt.hour < 20)]
    S2 = S4.copy(); S2['side'] = np.where(S2.side == 'buy', 'sell', 'buy')
    rng = np.random.default_rng(7)
    S1 = S4.copy(); S1['side'] = rng.choice(['buy', 'sell'], len(S1))
    F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
    s3 = []
    for t, f in F.iterrows():
        if not (4 <= t.hour < 20) or pd.isna(f.zscore_20): continue
        if f.zscore_20 <= -1.6 and f.distance_to_ema_20 <= -2.5: s3.append({'time': t + pd.Timedelta(minutes=1), 'side': 'buy'})
        if f.zscore_20 >= 1.6 and f.distance_to_ema_20 >= 2.5: s3.append({'time': t + pd.Timedelta(minutes=1), 'side': 'sell'})
    S3 = pd.DataFrame(s3)
    jours = pd.date_range('2026-09-24', '2026-11-30', freq='D')
    def horloge(seed, heures_cible=None):
        r = np.random.default_rng(seed); lignes = []
        for _ in range(len(S4)):
            j = r.choice(jours)
            h = int(r.choice(heures_cible)) if heures_cible is not None else int(r.integers(4, 20))
            lignes.append({'time': j + pd.Timedelta(hours=h, minutes=int(r.integers(0, 60))), 'side': r.choice(['buy', 'sell'])})
        return pd.DataFrame(lignes).sort_values('time')
    univers = {'S4_signaux_rejetes': S4, 'S2_inverse': S2, 'S1_cote_randomise': S1, 'S3_excursions': S3,
               'S5_session_apparie': horloge(11, heures_cible=S4.time.dt.hour.to_numpy())}
    for k in range(10): univers[f'S0_random_{k}'] = horloge(100 + k)
    for nom, df in univers.items(): df.to_csv(TMP54 / f'{nom}.csv', index=False)
    print({k: len(v) for k, v in univers.items()})
    return univers
