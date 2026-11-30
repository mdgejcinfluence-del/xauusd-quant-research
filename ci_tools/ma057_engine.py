#!/usr/bin/env python3
"""MA-057 moteur commun: grille 1s HFM, evenements S1 (MA-050) + C1
(MA-051), simulation d'un trade transforme (entree executable,
sortie TP/SL/timeout sur prix executable oppose). Lot 0,01:
1 USD de mouvement = 1 USD (convention MA-050/054)."""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_057'); O.mkdir(parents=True, exist_ok=True)
PAYOFF_REF = dict(tp=1.2, sl=1.8, timeout=900)

def charger():
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet')
    E50 = pd.read_csv('/tmp/ma050/events.csv', parse_dates=['time'])
    E51 = pd.read_csv('/tmp/ma051/events.csv', parse_dates=['time'])
    E = pd.concat([E50[E50.famille == 'S1'][['time', 'side', 'famille']],
                   E51[E51.famille == 'C1'][['time', 'side', 'famille']]]).sort_values('time')
    E = E[(E.time.dt.hour >= 4) & (E.time.dt.hour < 20)].reset_index(drop=True)
    return G, E

class Marche:
    def __init__(self, G):
        self.idx = G.index; self.bid = G.bid.to_numpy(); self.ask = G.ask.to_numpy()
        self.mid = (self.bid + self.ask) / 2; self.spread = self.ask - self.bid
        self.tsec = self.idx.astype('int64').to_numpy() // 10**9
    def i_de(self, t): return int(np.searchsorted(self.tsec, pd.Timestamp(t).timestamp()))
    def entree(self, i, s): return self.ask[i] if s > 0 else self.bid[i]
    def sortie(self, i, s): return self.bid[i] if s > 0 else self.ask[i]

def simuler_trade(M, i0, s, prix_entree, tp, sl, timeout, slip=0.0):
    """Retourne (pnl_usd_lot001, duree_s, motif) ou None si hors donnees."""
    fin = min(len(M.bid) - 1, i0 + timeout)
    if fin <= i0: return None
    sorties = M.sortie(slice(i0, fin + 1), s) if False else (M.bid[i0:fin + 1] if s > 0 else M.ask[i0:fin + 1])
    pnl = (sorties - prix_entree) * s - slip
    hit_tp = np.where(pnl >= tp)[0]; hit_sl = np.where(pnl <= -sl)[0]
    itp = int(hit_tp[0]) if len(hit_tp) else 10**9; isl = int(hit_sl[0]) if len(hit_sl) else 10**9
    if itp <= isl and itp < 10**9: return float(pnl[itp]), itp, 'TP'
    if isl < 10**9: return float(pnl[isl]), isl, 'SL'
    return float(pnl[-1]), len(pnl) - 1, 'TIMEOUT'

def metriques(df):
    if not len(df): return {'trades': 0, 'expectancy': None, 'profit_factor': None}
    p = df.pnl; gains, pertes = p[p > 0].sum(), -p[p < 0].sum()
    return {'trades': int(len(df)), 'expectancy': round(float(p.mean()), 4),
            'profit_factor': round(float(gains / pertes), 3) if pertes > 0 else None,
            'win_rate_pct': round(float((p > 0).mean() * 100), 1), 'pire_trade': round(float(p.min()), 2)}
