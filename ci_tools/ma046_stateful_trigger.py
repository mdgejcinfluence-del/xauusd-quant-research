#!/usr/bin/env python3
"""MA-046: machine d'etat de swing par sens (le flux T n'est pas
observable en simulation: etat par direction, declare). Prix courant
approxime par le close de la bougie M1 (pas du tick). Deterministe."""
import pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_046')

def generer_signaux(F, z_seuil=1.6, dist_seuil=2.5, z_reset=0.4, cooldown_min=30, confirm='ret3'):
    signaux = []
    etat = {1: 'NEUTRAL', -1: 'NEUTRAL'}; creux = {1: np.inf, -1: -np.inf}; dernier_fire = {}
    z = F.zscore_20.to_numpy(); dist = F.distance_to_ema_20.to_numpy(); ret3 = F.return_3m.to_numpy(); close = F.close.to_numpy()
    for i in range(len(F)):
        t = F.index[i]
        for s in (1, -1):
            ext = (-z[i] if s > 0 else z[i]) >= z_seuil or (-dist[i] if s > 0 else dist[i]) >= dist_seuil
            if etat[s] == 'NEUTRAL' and ext: etat[s] = 'ARMED'; creux[s] = close[i]
            elif etat[s] == 'ARMED':
                creux[s] = min(creux[s], close[i]) if s > 0 else max(creux[s], close[i])
                retournement = (ret3[i] > 0) if s > 0 else (ret3[i] < 0)
                if confirm == 'usd1': retournement = (close[i] - creux[s] >= 1.0) if s > 0 else (creux[s] - close[i] >= 1.0)
                if retournement and 4 <= t.hour < 20:
                    signaux.append({'time': t, 'side': 'buy' if s > 0 else 'sell'}); etat[s] = 'LOCKED'; dernier_fire[s] = t
            elif etat[s] == 'LOCKED':
                temps_ok = (t - dernier_fire[s]).total_seconds() >= cooldown_min * 60
                if (abs(z[i]) < z_reset or (s > 0 and dist[i] > 0) or (s < 0 and dist[i] < 0)) and temps_ok:
                    etat[s] = 'NEUTRAL'
    return pd.DataFrame(signaux)

if __name__ == '__main__':
    F = pd.read_parquet(O / 'hfm_m1_features.parquet') if (O / 'hfm_m1_features.parquet').exists() else pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
    for nom, kw in [('STATE_ret3_cd30', {}), ('STATE_usd1_cd30', {'confirm': 'usd1'}),
                    ('STATE_ret3_cd20', {'cooldown_min': 20}), ('STATE_ret3_cd45', {'cooldown_min': 45})]:
        S = generer_signaux(F, **kw); S.to_csv(O / f'signals_{nom}.csv', index=False)
        print(nom, len(S), 'signaux')
