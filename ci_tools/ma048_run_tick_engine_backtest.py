#!/usr/bin/env python3
"""MA-048 etape F/G: moteur experimental proprietaire
'XAUUSDc Tick Reversal Inventory DCA Engine v1' = mecanique MA-043
gelee (importee) + signaux tick MA-048 + execution bid/ask reelle
(BUY@Ask/Bid, SELL@Bid/Ask), grille 1 seconde issue des ticks.
Protections experimentales heritees de MA-043 (adverse_stop, age max),
declarees non originales. no_live_trading. Split dev/validation
chronologique; aucun parametre ajuste sur validation."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma043_engine import prix_moyen, objectif_edge, CFG

O = pathlib.Path('docs/checkpoints/MA_048'); DS = pathlib.Path('/tmp/ma048ds')

def charger_grille():
    grilles = []
    for p in sorted(DS.glob('hfm_ticks_*.parquet')):
        d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
        g = d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
        grilles.append(g)
    G = pd.concat(grilles).sort_index(); return G[~G.index.duplicated(keep='last')]

def simuler(G, signaux, cfg=CFG, glissement=0.0):
    sig = {}
    for _, s in signaux.iterrows(): sig.setdefault(s.time.floor('s'), s.side)
    paniers = []; inv = {1: None, -1: None}
    def fermer(s, t, px, motif):
        st = inv[s]; pm = prix_moyen(st['pos'])
        paniers.append({'debut': str(st['debut']), 'fin': str(t), 'side': 'buy' if s > 0 else 'sell',
                        'n_positions': len(st['pos']), 'prix_moyen': pm,
                        'pnl_usd_lot001': sum(s * (px - p) * cfg['lot'] * f for p, f in st['pos']),
                        'dd_usd_lot001': st['dd'], 'motif': motif, 'duree_min': (t - st['debut']).total_seconds() / 60})
        inv[s] = None
    for t in G.index:
        bid, ask = float(G.at[t, 'bid']), float(G.at[t, 'ask'])
        for s in (1, -1):
            st = inv[s]
            if st is None: continue
            px_exec = bid if s > 0 else ask  # prix de cloture executable
            pm = prix_moyen(st['pos']); latent = sum(s * (px_exec - p) * cfg['lot'] * f for p, f in st['pos'])
            st['dd'] = min(st['dd'], latent); adverse = -s * (px_exec - pm)
            if adverse >= cfg['adverse_stop_usd']: fermer(s, t, px_exec, 'HARD_RISK_STOP'); continue
            if (t - st['debut']).total_seconds() >= cfg['age_max_h'] * 3600: fermer(s, t, px_exec, 'AGE_MAX'); continue
            if s * (px_exec - pm) >= objectif_edge(len(st['pos']), cfg): fermer(s, t, px_exec, 'TARGET_EDGE'); continue
            pas = cfg['grid_buy'] if s > 0 else cfg['grid_sell']
            px_in = ask if s > 0 else bid
            ecart = (st['pos'][-1][0] - px_in) if s > 0 else (px_in - st['pos'][-1][0])
            if len(st['pos']) < cfg['max_pos'] and ecart >= pas and (t - st['dernier']).total_seconds() >= cfg['min_add_min'] * 60:
                st['pos'].append((px_in + (glissement if s > 0 else -glissement), 1.0)); st['dernier'] = t
        cote = sig.get(t)
        if cote:
            s = 1 if cote == 'buy' else -1
            if inv[s] is None:
                px_in = (ask + glissement) if s > 0 else (bid - glissement)
                inv[s] = {'pos': [(px_in, 1.0)], 'debut': t, 'dernier': t, 'dd': 0.0}
    return pd.DataFrame(paniers)

def bilan(P, nom):
    if not len(P): return {'periode': nom, 'paniers': 0}
    gains = P[P.pnl_usd_lot001 > 0].pnl_usd_lot001.sum(); pertes = -P[P.pnl_usd_lot001 < 0].pnl_usd_lot001.sum()
    return {'periode': nom, 'paniers': int(len(P)), 'buy': int((P.side == 'buy').sum()), 'sell': int((P.side == 'sell').sum()),
            'taille_moy': round(float(P.n_positions.mean()), 2), 'taille_max': int(P.n_positions.max()),
            'profonds_4plus': int((P.n_positions >= 4).sum()), 'net_usd_lot001': round(float(P.pnl_usd_lot001.sum()), 2),
            'profit_factor': round(float(gains / pertes), 3) if pertes > 0 else None,
            'esperance_par_panier': round(float(P.pnl_usd_lot001.mean()), 3),
            'dd_flottant_min_usd_lot001': round(float(P.dd_usd_lot001.min()), 2),
            'duree_med_min': round(float(P.duree_min.median()), 1),
            'motifs': P.motif.value_counts().to_dict()}

def main():
    S = pd.read_csv(O / 'tick_candidate_signals.csv', parse_dates=['time'])
    G = charger_grille(); print('grille 1s:', len(G))
    resultats = {}
    for nom, sig in [('tout', S), ('developpement_sept_oct', S[S.time < '2026-11-01']), ('validation_nov', S[S.time >= '2026-11-01'])]:
        P = simuler(G, sig); P.to_csv(O / f'tick_engine_backtest_baskets_{nom}.csv', index=False)
        resultats[nom] = bilan(P, nom); print(resultats[nom])
    P0 = simuler(G, S, glissement=0.05); resultats['stress_glissement_0.05'] = bilan(P0, 'stress')
    (O / 'ENGINE_RESULTS.json').write_text(json.dumps(resultats, indent=1, default=str))
    pd.DataFrame([resultats[k] for k in ('tout', 'developpement_sept_oct', 'validation_nov')]).to_csv(O / 'tick_engine_backtest_trades.csv', index=False)

if __name__ == '__main__': main()
