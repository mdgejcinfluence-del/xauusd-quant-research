#!/usr/bin/env python3
"""MA-050 Couche B: DCA herite MA-043 sur le signal retenu — execute
UNIQUEMENT si un signal passe la Couche A. Sinon, ecrit le rejet."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
O = pathlib.Path('docs/checkpoints/MA_050'); TMP = pathlib.Path('/tmp/ma050')
def main():
    V = pd.read_csv(O / 'SIGNAL_VERDICT.csv'); rets = V[V.passe_couche_B]
    if not len(rets):
        (O / 'INVENTORY_ENGINE.json').write_text(json.dumps({'statut': 'non_execute_DCA_rejete', 'raison': 'aucun signal n a passe la Couche A; le DCA ne doit pas masquer un signal sans edge'}))
        print('Couche B non executee: aucun signal retenu'); return
    from ma043_engine import prix_moyen, objectif_edge, CFG
    fam = rets.iloc[0].famille
    G = pd.read_parquet(TMP / 'grid1s.parquet'); E = pd.read_csv(TMP / 'events.csv', parse_dates=['time'])
    sig = {r.time.floor('s'): r.side for _, r in E[E.famille == fam].iterrows()}
    cfg = dict(CFG); paniers = []; inv = {1: None, -1: None}
    def fermer(s, t, px, motif):
        st = inv[s]; pm = prix_moyen(st['pos'])
        paniers.append({'debut': str(st['debut']), 'fin': str(t), 'side': 'buy' if s > 0 else 'sell', 'n_positions': len(st['pos']),
                        'pnl_usd_lot001': sum(s * (px - p) * cfg['lot'] * f for p, f in st['pos']), 'dd_usd': st['dd'], 'motif': motif,
                        'periode': 'dev' if st['debut'] < pd.Timestamp('2026-11-01') else 'valid'})
        inv[s] = None
    for t in G.index:
        bid, ask = float(G.at[t, 'bid']), float(G.at[t, 'ask'])
        for s in (1, -1):
            st = inv[s]
            if st is None: continue
            px = bid if s > 0 else ask; pm = prix_moyen(st['pos'])
            st['dd'] = min(st['dd'], sum(s * (px - p) * cfg['lot'] * f for p, f in st['pos']))
            if -s * (px - pm) >= cfg['adverse_stop_usd']: fermer(s, t, px, 'HARD_RISK_STOP'); continue
            if (t - st['debut']).total_seconds() >= cfg['age_max_h'] * 3600: fermer(s, t, px, 'AGE_MAX'); continue
            if s * (px - pm) >= objectif_edge(len(st['pos']), cfg): fermer(s, t, px, 'TARGET_EDGE'); continue
            px_in = ask if s > 0 else bid; pas = cfg['grid_buy'] if s > 0 else cfg['grid_sell']
            ecart = (st['pos'][-1][0] - px_in) if s > 0 else (px_in - st['pos'][-1][0])
            if len(st['pos']) < cfg['max_pos'] and ecart >= pas and (t - st['dernier']).total_seconds() >= cfg['min_add_min'] * 60:
                st['pos'].append((px_in, 1.0)); st['dernier'] = t
        cote = sig.get(t)
        if cote:
            s = 1 if cote == 'buy' else -1
            if inv[s] is None: inv[s] = {'pos': [((ask if s > 0 else bid), 1.0)], 'debut': t, 'dernier': t, 'dd': 0.0}
    P = pd.DataFrame(paniers); P.to_csv(O / 'inventory_engine_baskets.csv', index=False)
    res = {p: {'paniers': int(len(g)), 'net': round(float(g.pnl_usd_lot001.sum()), 2)} for p, g in P.groupby('periode')}
    (O / 'INVENTORY_ENGINE.json').write_text(json.dumps({'statut': 'execute', 'famille': fam, 'resultats': res}, indent=1)); print(res)
if __name__ == '__main__': main()
