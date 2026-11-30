#!/usr/bin/env python3
"""MA-058 Experience A: replay aveugle. Pour chaque panier reel,
le moteur recoit UNIQUEMENT (open_first, side) du premier ticket.
Il ne lit jamais close_*, profit, ni la composition du panier reel.
M0: position unique, TP 1,6, hard stop 35, age 24 h (= P5 MA-054).
M1: inventaire fige MA-043/MA-054 (grille 3,0, min 5 min, max 10,
edges 1,6/1,4/0,3, hard stop 35, age 24 h). Reimplementation
fidèle de ma054_inventory_policy_engine sur fenetre glissante,
avec journal de decisions. Grille 5 s bid/ask reelle."""
import hashlib, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_058')
CONFIGS = {'M0_no_management': {'ajouts': False, 'max_pos': 1, 'edges': (1.6, 1.6, 1.6)},
           'M1_iroharo_like': {'ajouts': True, 'max_pos': 10, 'edges': (1.6, 1.4, 0.3)}}
GRID, MIN_ADD, HARD, AGE = 3.0, 300, 35.0, 86400
def edge(n, cfg): return cfg['edges'][0] if n == 1 else (cfg['edges'][1] if n <= 3 else cfg['edges'][2])
def rejouer(bid, ask, tsec, temps, i0, s, cfg, basket_id, moteur):
    pos = [(float(ask[i0] if s > 0 else bid[i0]), i0)]; dernier = tsec[i0]; dd = 0.0; log = []
    log.append({'time': str(temps[i0]), 'basket_id': basket_id, 'moteur': moteur, 'event': 'OPEN', 'price': pos[0][0], 'depth': 1})
    fin = min(len(bid) - 1, i0 + AGE // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid[i] if s > 0 else ask[i]; pm = float(np.mean([p for p, _ in pos]))
        latent = sum(s * (pxs - p) for p, _ in pos)  # USD de prix x unites (x0,01 plus tard)
        dd = min(dd, latent * 0.01); adverse = -s * (pxs - pm)
        if adverse >= HARD: motif = 'HARD_STOP'; break
        if tsec[i] - tsec[i0] >= AGE: motif = 'AGE_MAX'; break
        if s * (pxs - pm) >= edge(len(pos), cfg): motif = 'TARGET'; break
        if cfg['ajouts'] and len(pos) < cfg['max_pos']:
            px_in = ask[i] if s > 0 else bid[i]; ec = (pos[-1][0] - px_in) if s > 0 else (px_in - pos[-1][0])
            if ec >= GRID and tsec[i] - dernier >= MIN_ADD:
                pos.append((float(px_in), i)); dernier = tsec[i]
                log.append({'time': str(temps[i]), 'basket_id': basket_id, 'moteur': moteur, 'event': 'ADD', 'price': float(px_in), 'depth': len(pos)})
    else:
        i = fin; motif = 'FIN_DONNEES'
    pxs = bid[i] if s > 0 else ask[i]; pm = float(np.mean([p for p, _ in pos]))
    pnl01 = sum(s * (pxs - p) for p, _ in pos) * 0.01  # convention MA-054 (lot 0,01 par unite)
    log.append({'time': str(temps[i]), 'basket_id': basket_id, 'moteur': moteur, 'event': 'EXIT_' + motif, 'price': float(pxs), 'depth': len(pos)})
    return {'basket_id': basket_id, 'moteur': moteur, 'debut': temps[i0], 'fin': temps[i], 'side': 'buy' if s > 0 else 'sell',
            'n_positions': len(pos), 'prix_moyen': pm, 'pnl_usd_lot001': float(pnl01),
            'pnl_par_unite_usd_prix': float(pnl01 / (len(pos) * 0.01)), 'max_floating_dd_usd': float(dd),
            'motif': motif, 'duree_min': (tsec[i] - tsec[i0]) / 60}, log
def main():
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index; tsec = temps.astype('int64').to_numpy() // 10**9
    B = pd.read_csv(O / 'trader003_baskets_normalized.csv', parse_dates=['open_first'])
    h = hashlib.sha256(json.dumps(CONFIGS, sort_keys=True, default=str).encode()).hexdigest()[:16]
    resultats, logs = [], []
    for _, b in B.iterrows():
        i0 = int(np.searchsorted(tsec, b.open_first.timestamp()))
        if i0 >= len(G): continue
        s = 1 if b.side == 'buy' else -1
        for nom, cfg in CONFIGS.items():
            r, lg = rejouer(bid, ask, tsec, temps, i0, s, cfg, b.basket_id, nom)
            r['config_hash'] = h; resultats.append(r); logs += lg
    R = pd.DataFrame(resultats); R.to_csv(O / 'forced_entry_replay_results.csv', index=False)
    pd.DataFrame(logs).to_csv(O / 'forced_entry_replay_decision_log.csv', index=False)
    print(R.groupby('moteur').agg(paniers=('pnl_usd_lot001', 'size'), pnl_par_unite_med=('pnl_par_unite_usd_prix', 'median'),
          profondeur_max=('n_positions', 'max'), hard_stops=('motif', lambda m: (m == 'HARD_STOP').sum())).to_string())
if __name__ == '__main__': main()
