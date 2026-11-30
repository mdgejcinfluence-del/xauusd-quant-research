#!/usr/bin/env python3
"""MA-051: grille 1 s (identique MA-050) + evenements de continuation
C1-C4. Features strictement passees; aucun look-ahead."""
import pathlib
import numpy as np, pandas as pd
DS = pathlib.Path('/tmp/ma048ds'); TMP = pathlib.Path('/tmp/ma051'); TMP.mkdir(exist_ok=True)
O = pathlib.Path('docs/checkpoints/MA_051'); O.mkdir(parents=True, exist_ok=True)

def charger_grille():
    morceaux = []
    for p in sorted(DS.glob('hfm_ticks_*.parquet')):
        d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
        morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
    G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    G.to_parquet(TMP / 'grid1s.parquet'); return G

def evenements(G):
    mid = G.mid
    evts = []; dernier = {}
    def cd(cle, t, m=15):
        if cle in dernier and (t - dernier[cle]).total_seconds() < m * 60: return True
        dernier[cle] = t; return False
    idx = G.index; mv = mid.to_numpy(); sp = G.spread.to_numpy()
    def roll(fen, f): return getattr(mid.rolling(fen), f)().to_numpy()
    haut15, bas15 = roll(900, 'max'), roll(900, 'min')
    haut5, bas5 = roll(300, 'max'), roll(300, 'min')
    range5 = haut5 - bas5
    q70_range5_dev = float(pd.Series(range5[idx < '2026-11-01']).quantile(0.7))
    etat_c2 = {}
    for i in range(901, len(G) - 1):
        t = idx[i]
        if not (4 <= t.hour < 20) or sp[i] > 0.45: continue
        # C1a: breakout 15 min + acceptation 5 s au-dela du niveau
        if mv[i] > haut15[i - 6] + 0.25 and mv[i - 5] > haut15[i - 6] and not cd('C1buy', t):
            evts.append({'time': t, 'side': 'buy', 'famille': 'C1', 'declencheur': mv[i] - haut15[i - 6]})
        if mv[i] < bas15[i - 6] - 0.25 and mv[i - 5] < bas15[i - 6] and not cd('C1sell', t):
            evts.append({'time': t, 'side': 'sell', 'famille': 'C1', 'declencheur': bas15[i - 6] - mv[i]})
        # C2: pullback puis reprise apres breakout (machine simple)
        for s, cle in ((1, 'buy'), (-1, 'sell')):
            st = etat_c2.get(cle)
            if st is None:
                niveau = haut15[i - 1] if s > 0 else bas15[i - 1]
                if (s > 0 and mv[i] > niveau + 0.25) or (s < 0 and mv[i] < niveau - 0.25):
                    etat_c2[cle] = {'niveau': niveau, 't0': t, 'pullback': False}
            else:
                niveau = st['niveau']
                if (t - st['t0']).total_seconds() > 120: etat_c2[cle] = None
                elif s > 0 and mv[i] <= niveau + 0.25: st['pullback'] = True
                elif s < 0 and mv[i] >= niveau - 0.25: st['pullback'] = True
                elif st['pullback'] and ((s > 0 and mv[i] >= niveau + 0.25) or (s < 0 and mv[i] <= niveau - 0.25)):
                    if not cd('C2' + cle, t): evts.append({'time': t, 'side': cle, 'famille': 'C2', 'declencheur': abs(mv[i] - niveau)})
                    etat_c2[cle] = None
        # C4: expansion de volatilite + momentum 30 s
        if i > 31:
            mom30 = mv[i] - mv[i - 30]
            if range5[i] >= q70_range5_dev and mom30 >= 0.5 and not cd('C4buy', t):
                evts.append({'time': t, 'side': 'buy', 'famille': 'C4', 'declencheur': mom30})
            if range5[i] >= q70_range5_dev and mom30 <= -0.5 and not cd('C4sell', t):
                evts.append({'time': t, 'side': 'sell', 'famille': 'C4', 'declencheur': -mom30})
    # C3: cloture M1 extreme + continuation buffer 0,10 dans les 10 s
    bars = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_bars.parquet').set_index('time').sort_index()
    cl = (bars.close - bars.low) / (bars.high - bars.low).replace(0, np.nan)
    med_range_dev = float((bars.high - bars.low)[bars.index < '2026-11-01'].median())
    for t, b in bars.iterrows():
        if (b.high - b.low) < med_range_dev: continue
        debut = t + pd.Timedelta(minutes=1); w = G.loc[debut:debut + pd.Timedelta(seconds=10)]
        if not len(w): continue
        if b.close > b.open and cl.loc[t] >= 0.8:
            ok = w[w.mid > b.high + 0.10]
            if len(ok): evts.append({'time': ok.index[0], 'side': 'buy', 'famille': 'C3', 'declencheur': float(b.close - b.open)})
        if b.close < b.open and cl.loc[t] <= 0.2:
            ok = w[w.mid < b.low - 0.10]
            if len(ok): evts.append({'time': ok.index[0], 'side': 'sell', 'famille': 'C3', 'declencheur': float(b.open - b.close)})
    E = pd.DataFrame(evts).sort_values('time'); E.to_csv(TMP / 'events.csv', index=False)
    pd.DataFrame([{'famille': f, 'description': d, 'statut': 'candidat'} for f, d in
                  [('C1', 'breakout 15 min buffer 0,25 + acceptation 5 s'), ('C2', 'pullback continuation apres breakout (<=120 s, tol/reprise 0,25)'),
                   ('C3', 'cloture M1 extreme + continuation 0,10 dans 10 s'), ('C4', 'range 5 min >= q70 dev + momentum 30 s >= 0,5 USD')]]).to_csv(O / 'continuation_candidate_catalog.csv', index=False)
    print(E.famille.value_counts().to_dict())

if __name__ == '__main__':
    G = charger_grille(); print('grille 1s:', len(G)); evenements(G)
