#!/usr/bin/env python3
"""MA-043: moteur XAUUSDC Inventory DCA Liquidity Provider (deterministe,
hors ligne, aucun ordre reel). Configuration: configs/iroharo_inventory_dca_v1.yaml
(valeurs reprises en constantes documentees). Signal initial ESTIME
(EMA20, z-score MAD/std 60 min, impulsion 3 min); grille et sorties
DEDUITES du releve (MA-043 Mode A). Flux simule unique par direction:
la semantique des codes T est inconnue, aucun flux par code T n est invente."""
import numpy as np, pandas as pd

CFG = dict(grid_buy=3.28, grid_sell=3.13, min_add_min=5, max_pos=10, lot=0.01,
           tp1=1.7, tp23=1.5, tp4=0.35, adverse_stop_usd=35.0, age_max_h=24,
           session=(4, 20), spread_max=1.0, decalage_serveur_h=3)

def prix_moyen(pos):
    return float(np.average([p for p, _ in pos], weights=[f for _, f in pos]))

def objectif_edge(n, cfg=CFG):
    return cfg['tp1'] if n == 1 else (cfg['tp23'] if n <= 3 else cfg['tp4'])

def simuler_dca(bid, ask, temps, cfg=CFG, trail=False):
    n = len(bid); mid = (bid + ask) / 2.0
    ema = pd.Series(mid).ewm(span=20, adjust=False).mean().to_numpy()
    sigma = pd.Series(mid).diff().rolling(60).std().to_numpy()
    paniers, logs = [], []
    inv = {1: None, -1: None}  # side -> dict(pos, debut, dd_usd)
    def fermer(side, t, px, motif):
        st = inv[side]; pos = st['pos']; pm = prix_moyen(pos)
        argent = sum(side * (px - p) * cfg['lot'] * f for p, f in pos)
        paniers.append({'debut': str(st['debut']), 'fin': str(t), 'signe': side, 'n_positions': len(pos),
                        'prix_moyen': pm, 'pnl_usd': argent, 'dd_usd': st['dd'], 'motif': motif,
                        'duree_min': (t - st['debut']).total_seconds() / 60, 'ouvert': 0})
        logs.append({'time': str(t), 'side': side, 'action': 'close', 'reason': motif, 'price': px,
                     'p_avg': pm, 'n_positions': len(pos)})
        inv[side] = None
    for i in range(n):
        t = temps[i]
        for s in (1, -1):
            st = inv[s]
            if st is None: continue
            pos = st['pos']; pm = prix_moyen(pos)
            latent = sum(s * (mid[i] - p) * cfg['lot'] * f for p, f in pos); st['dd'] = min(st['dd'], latent)
            edge = (bid[i] - pm) if s > 0 else (pm - ask[i])
            adverse = (pm - mid[i]) if s > 0 else (mid[i] - pm)
            if adverse >= cfg['adverse_stop_usd']:
                fermer(s, t, bid[i] if s > 0 else ask[i], 'HARD_RISK_STOP'); continue
            if (t - st['debut']).total_seconds() >= cfg['age_max_h'] * 3600:
                fermer(s, t, bid[i] if s > 0 else ask[i], 'AGE_MAX'); continue
            if trail and st.get('trail_px') is not None:
                if edge >= st['trail_px']: st['trail_px'] = edge
                if st['trail_px'] - edge >= 0.6:
                    fermer(s, t, bid[i] if s > 0 else ask[i], 'TRAIL'); continue
            elif edge >= objectif_edge(len(pos), cfg):
                if trail and edge >= objectif_edge(len(pos), cfg) + 1.5:
                    st['trail_px'] = edge; logs.append({'time': str(t), 'side': s, 'action': 'trail_on',
                                                        'reason': 'strong_return', 'price': mid[i], 'p_avg': pm, 'n_positions': len(pos)})
                else:
                    fermer(s, t, bid[i] if s > 0 else ask[i], 'TARGET_EDGE'); continue
            if inv[s] is None: continue
            pas = cfg['grid_buy'] if s > 0 else cfg['grid_sell']
            ecart = (pos[-1][0] - ask[i]) if s > 0 else (bid[i] - pos[-1][0])
            if len(pos) < cfg['max_pos'] and ecart >= pas and (t - st['dernier']).total_seconds() >= cfg['min_add_min'] * 60:
                pos.append((float(ask[i] if s > 0 else bid[i]), 1.0)); st['dernier'] = t
                logs.append({'time': str(t), 'side': s, 'action': 'add', 'reason': 'DCA_ADD',
                             'price': pos[-1][0], 'p_avg': prix_moyen(pos), 'n_positions': len(pos)})
        heure_srv = (t.hour + cfg['decalage_serveur_h']) % 24
        if not (cfg['session'][0] <= heure_srv < cfg['session'][1]): continue
        if ask[i] - bid[i] > cfg['spread_max']: continue
        if i < 61 or np.isnan(sigma[i]): continue
        z = (mid[i] - ema[i]) / max(sigma[i], 1e-9); impulsion = mid[i] - mid[i - 3]
        signal = 0
        if mid[i] <= ema[i] - 2.5 and z <= -1.6 and impulsion <= -1.2: signal = 1
        elif mid[i] >= ema[i] + 2.5 and z >= 1.6 and impulsion >= 1.2: signal = -1
        if signal and inv[signal] is None:
            px = float(ask[i] if signal > 0 else bid[i])
            inv[signal] = {'pos': [(px, 1.0)], 'debut': t, 'dernier': t, 'dd': 0.0}
            logs.append({'time': str(t), 'side': signal, 'action': 'open', 'reason': 'INITIAL_SIGNAL',
                         'price': px, 'p_avg': px, 'n_positions': 1})
    for s in (1, -1):
        if inv[s] is not None:
            st = inv[s]; pos = st['pos']; pm = prix_moyen(pos)
            argent = sum(s * (mid[-1] - p) * cfg['lot'] * f for p, f in pos)
            paniers.append({'debut': str(st['debut']), 'fin': str(temps[-1]), 'signe': s, 'n_positions': len(pos),
                            'prix_moyen': pm, 'pnl_usd': argent, 'dd_usd': st['dd'], 'motif': 'censure_fin',
                            'duree_min': (temps[-1] - st['debut']).total_seconds() / 60, 'ouvert': 1})
    return paniers, logs
