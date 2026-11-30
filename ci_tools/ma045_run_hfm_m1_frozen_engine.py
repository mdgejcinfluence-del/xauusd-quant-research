#!/usr/bin/env python3
"""MA-045: moteur complet fige = mecanique MA-043 (importee, non modifiee
dans son fichier) + trigger HFM-M1 retournement. Sur M1, bid/ask sont
absents: le close sert de prix des deux cotes (proxy declare). Le signal
initial de ma043_engine est remplace par le trigger MA-045 dans cette
copie de boucle; la mecanique de panier (grille, prix moyen, targets,
stops) est celle de ma043_engine, reutilisee via ses fonctions."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma043_engine import prix_moyen, objectif_edge, CFG
from ma045_compute_hfm_m1_features import charger_features

O = pathlib.Path('docs/checkpoints/MA_045')
def simuler_m1(F, cfg=CFG):
    temps = F.index; close = F.close.to_numpy()
    paniers = []; inv = {1: None, -1: None}
    def fermer(s, t, px, motif):
        st = inv[s]; pos = st['pos']; pm = prix_moyen(pos)
        paniers.append({'debut': str(st['debut']), 'fin': str(t), 'signe': s, 'n_positions': len(pos),
                        'prix_moyen': pm, 'pnl_usd': sum(s * (px - p) * cfg['lot'] * f for p, f in pos),
                        'dd_usd': st['dd'], 'motif': motif, 'duree_min': (t - st['debut']).total_seconds() / 60, 'ouvert': 0})
        inv[s] = None
    z = F.zscore_20.to_numpy(); dist = F.distance_to_ema_20.to_numpy(); ret3 = F.return_3m.to_numpy()
    for i in range(len(F)):
        t = temps[i]
        for s in (1, -1):
            st = inv[s]
            if st is None: continue
            pos = st['pos']; pm = prix_moyen(pos)
            latent = sum(s * (close[i] - p) * cfg['lot'] * f for p, f in pos); st['dd'] = min(st['dd'], latent)
            edge = s * (close[i] - pm); adverse = -s * (close[i] - pm)
            if adverse >= cfg['adverse_stop_usd']: fermer(s, t, close[i], 'HARD_RISK_STOP'); continue
            if (t - st['debut']).total_seconds() >= cfg['age_max_h'] * 3600: fermer(s, t, close[i], 'AGE_MAX'); continue
            if edge >= objectif_edge(len(pos), cfg): fermer(s, t, close[i], 'TARGET_EDGE'); continue
            pas = cfg['grid_buy'] if s > 0 else cfg['grid_sell']
            ecart = (pos[-1][0] - close[i]) if s > 0 else (close[i] - pos[-1][0])
            if len(pos) < cfg['max_pos'] and ecart >= pas and (t - st['dernier']).total_seconds() >= cfg['min_add_min'] * 60:
                pos.append((float(close[i]), 1.0)); st['dernier'] = t
        if not (4 <= t.hour < 20): continue
        if i < 61 or np.isnan(z[i]): continue
        s = 0
        if z[i] <= -1.6 and dist[i] <= -2.5 and ret3[i] > 0: s = 1
        elif z[i] >= 1.6 and dist[i] >= 2.5 and ret3[i] < 0: s = -1
        if s and inv[s] is None:
            inv[s] = {'pos': [(float(close[i]), 1.0)], 'debut': t, 'dernier': t, 'dd': 0.0}
    return paniers

if __name__ == '__main__':
    F = charger_features()
    p = simuler_m1(F)
    P = pd.DataFrame(p); P.to_csv(O / 'PANIERS_MOTEUR_FIGE.csv', index=False)
    print('paniers simules moteur fige:', len(P), '| fermes:', int((P.ouvert == 0).sum()),
          '| net USD lot 0,01:', round(float(P[P.ouvert == 0].pnl_usd.sum()), 2),
          '| taille moyenne:', round(float(P.n_positions.mean()), 2), '| max:', int(P.n_positions.max()),
          '| profonds (4+):', round(float((P.n_positions >= 4).mean() * 100), 1), '%')
