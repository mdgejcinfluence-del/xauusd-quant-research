#!/usr/bin/env python3
"""MA-051 Couche B (seulement si signal valide): B1 single-shot et
B2 add-to-winners (ajout unique a +1,5 USD de profit, sortie panier
aux memes TP/SL sur prix moyen). Sinon rejet ecrit, rien n'est force."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
O = pathlib.Path('docs/checkpoints/MA_051'); TMP = pathlib.Path('/tmp/ma051')
def main():
    V = pd.read_csv(O / 'SIGNAL_VERDICT.csv'); rets = V[V.passe]
    if not len(rets):
        (O / 'ENGINE.json').write_text(json.dumps({'statut': 'non_execute_aucun_signal_valide'}))
        pd.DataFrame().to_csv(O / 'continuation_engine_trades.csv', index=False)
        print('Couche B non executee'); return
    r = rets.iloc[0]; G = pd.read_parquet(TMP / 'grid1s.parquet'); E = pd.read_csv(TMP / 'events.csv', parse_dates=['time'])
    ev = E[E.famille == r.famille]
    bid = G.bid.to_numpy(); ask = G.ask.to_numpy(); idx = G.index; pos = {t: i for i, t in enumerate(idx)}
    trades = []
    for _, e in ev.iterrows():
        i0 = pos.get(e.time)
        if i0 is None: continue
        s = 1 if e.side == 'buy' else -1; px_exec = bid if s > 0 else ask
        positions = [(ask[i0] if s > 0 else bid[i0], i0)]; ajoute = False; sortie = None; motif = 'TIMEOUT'; fin = min(i0 + int(r.timeout_min) * 60, len(G) - 1)
        for j in range(i0 + 1, fin + 1):
            pm = np.mean([p for p, _ in positions]); gain = s * (px_exec[j] - pm)
            if not ajoute and gain >= 1.5 and len(positions) == 1:
                positions.append((ask[j] if s > 0 else bid[j], j)); ajoute = True; continue
            if gain >= r.tp: sortie, motif = px_exec[j], 'TP'; break
            if gain <= -r.sl: sortie, motif = px_exec[j], 'SL'; break
        if sortie is None: sortie = px_exec[fin]
        trades.append({'time': e.time, 'side': e.side, 'n_positions': len(positions), 'pnl_usd': sum(s * (sortie - p) for p, _ in positions), 'motif': motif,
                       'periode': 'dev' if e.time < pd.Timestamp('2026-11-01') else 'valid'})
    P = pd.DataFrame(trades); P.to_csv(O / 'continuation_engine_trades.csv', index=False)
    res = {p: {'trades': int(len(g)), 'net': round(float(g.pnl_usd.sum()), 2)} for p, g in P.groupby('periode')}
    (O / 'ENGINE.json').write_text(json.dumps({'statut': 'execute_B1_B2', 'famille': r.famille, 'resultats': res}, indent=1)); print(res)
if __name__ == '__main__': main()
