#!/usr/bin/env python3
"""MA-054: moteur de politique d'inventaire (cycle complet).
Politique figee heritee de MA-043: ajouts contraires tous les 3,0 USD
depuis la derniere entree, delai min 5 min, max 10 positions, sortie
au prix moyen pondere + edge decroissant (1,6 / 1,4 / 0,3),
hard stop adverse 35 USD (experimental), age max 24 h (experimental).
Un seul panier a la fois (les seeds pendant un panier ouvert sont
ignores et comptes). Execution bid/ask reelle. P5 = sans ajout."""
import numpy as np, pandas as pd

POLITIQUES = {
    'P1_iroharo_like': {'ajouts': True, 'grid': 3.0, 'min_add_s': 300, 'max_pos': 10,
                        'edges': (1.6, 1.4, 0.3), 'hard_stop': 35.0, 'age_max_s': 86400},
    'P2_vol_adjusted': {'ajouts': True, 'grid': None, 'min_add_s': 300, 'max_pos': 8,
                        'edges': (1.6, 1.4, 0.3), 'hard_stop': 35.0, 'age_max_s': 86400},
    'P5_no_add': {'ajouts': False, 'grid': 3.0, 'min_add_s': 300, 'max_pos': 1,
                  'edges': (1.6, 1.6, 1.6), 'hard_stop': 35.0, 'age_max_s': 86400},
}

def edge_cible(n, pol):
    e = pol['edges']
    return e[0] if n == 1 else (e[1] if n <= 3 else e[2])

def simuler(G, seeds, politique='P1_iroharo_like', glissement=0.0, spread_choc=1.0):
    """G: DataFrame 5s (bid, ask). seeds: DataFrame(time, side)."""
    pol = POLITIQUES[politique]
    bid = G.bid.to_numpy(); ask = G.ask.to_numpy(); mid = (bid + ask) / 2
    spread = ask - bid
    vol15 = pd.Series(mid).rolling(180).std().to_numpy()  # grille 5s: 180 pas = 15 min
    temps = G.index
    tsec = temps.astype('int64') // 10**9
    seed_map = {}
    for _, s in seeds.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(s.time).timestamp()))
        if i < len(G): seed_map.setdefault(i, s.side)
    cycles = []; inv = None; ignores = 0
    def fermer(i, motif):
        nonlocal inv
        s = inv['side']; px = (bid[i] - glissement - (spread_choc - 1) * spread[i] / 2) if s > 0 else (ask[i] + glissement + (spread_choc - 1) * spread[i] / 2)
        pm = np.average([p for p, _ in inv['pos']], weights=[f for _, f in inv['pos']])
        cycles.append({'debut': temps[inv['i0']], 'fin': temps[i], 'side': 'buy' if s > 0 else 'sell',
                       'n_positions': len(inv['pos']), 'prix_moyen': pm,
                       'pnl_usd_lot001': float(sum(s * (px - p) * 0.01 * f for p, f in inv['pos'])),
                       'max_floating_dd_usd': inv['dd'], 'motif': motif,
                       'duree_min': (tsec[i] - tsec[inv['i0']]) / 60,
                       'periode': 'dev' if temps[inv['i0']] < pd.Timestamp('2026-11-01') else 'valid'})
        inv = None
    for i in range(len(G)):
        if inv is not None:
            s = inv['side']; px_exec = bid[i] if s > 0 else ask[i]
            pm = np.average([p for p, _ in inv['pos']], weights=[f for _, f in inv['pos']])
            latent = sum(s * (px_exec - p) * 0.01 * f for p, f in inv['pos'])
            inv['dd'] = min(inv['dd'], float(latent))
            adverse = -s * (px_exec - pm)
            if adverse >= pol['hard_stop']: fermer(i, 'HARD_STOP'); 
            elif tsec[i] - tsec[inv['i0']] >= pol['age_max_s']: fermer(i, 'AGE_MAX')
            elif s * (px_exec - pm) >= edge_cible(len(inv['pos']), pol): fermer(i, 'TARGET')
            elif pol['ajouts'] and len(inv['pos']) < pol['max_pos']:
                pas = pol['grid'] if pol['grid'] else max(2.5, 1.0 * (vol15[i] if not np.isnan(vol15[i]) else 2.5))
                px_in = ask[i] if s > 0 else bid[i]
                ecart = (inv['pos'][-1][0] - px_in) if s > 0 else (px_in - inv['pos'][-1][0])
                if ecart >= pas and tsec[i] - inv['dernier_t'] >= pol['min_add_s']:
                    inv['pos'].append((px_in + (glissement if s > 0 else -glissement), 1.0)); inv['dernier_t'] = tsec[i]
        if inv is None and i in seed_map:
            s = 1 if seed_map[i] == 'buy' else -1
            px_in = (ask[i] + glissement + (spread_choc - 1) * spread[i] / 2) if s > 0 else (bid[i] - glissement - (spread_choc - 1) * spread[i] / 2)
            inv = {'side': s, 'pos': [(float(px_in), 1.0)], 'i0': i, 'dernier_t': tsec[i], 'dd': 0.0}
        elif inv is not None and i in seed_map: ignores += 1
    C = pd.DataFrame(cycles)
    return C, ignores

def metriques_cycles(C):
    if not len(C): return {'cycles': 0}
    g = C[C.pnl_usd_lot001 > 0].pnl_usd_lot001.sum(); p = -C[C.pnl_usd_lot001 < 0].pnl_usd_lot001.sum()
    return {'cycles': int(len(C)), 'net_usd_lot001': round(float(C.pnl_usd_lot001.sum()), 2),
            'cycle_expectancy': round(float(C.pnl_usd_lot001.mean()), 3),
            'profit_factor': round(float(g / p), 3) if p > 0 else None,
            'win_rate_pct': round(float((C.pnl_usd_lot001 > 0).mean() * 100), 1),
            'pire_cycle_usd': round(float(C.pnl_usd_lot001.min()), 2),
            'max_floating_dd_usd': round(float(C.max_floating_dd_usd.min()), 2),
            'return_sur_max_dd': round(float(C.pnl_usd_lot001.sum() / abs(C.max_floating_dd_usd.min())), 2) if C.max_floating_dd_usd.min() < 0 else None,
            'hard_stops': int((C.motif == 'HARD_STOP').sum()), 'profonds_4plus': int((C.n_positions >= 4).sum()),
            'profondeur_max': int(C.n_positions.max()), 'duree_med_min': round(float(C.duree_min.median()), 1)}
