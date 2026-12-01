#!/usr/bin/env python3
"""MA-068 Phase 5 (candidats): familles MA-059 (S1, S3, C1, C2,
BURST) recalculees sur la grille externe 2026 avec les memes
formules (zscore M1 EMA20/sigma 60 reconstitue depuis la grille
externe), features point-in-time MA-059 reutilisees telles quelles."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma059_build_entry_features import calculer_features
O = pathlib.Path('docs/checkpoints/MA_068'); TMP = pathlib.Path('/tmp/ma068')
def main():
    morceaux = [pd.read_parquet(TMP / f'ext_grid_2026-{m:02d}.parquet') for m in range(1, 10)]
    G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    mid = G.mid
    bars = mid.resample('1min').agg(['first', 'max', 'min', 'last']).dropna(); bars.columns = ['open', 'high', 'low', 'close']
    c = bars.close; ema20 = c.ewm(span=20, adjust=False).mean(); sig = c.diff().rolling(60).std()
    zmap = ((c - ema20) / sig)
    G['z'] = zmap.reindex(G.index.floor('min')).to_numpy()
    G['bounce_low'] = mid - mid.rolling(300).min(); G['drop_high'] = mid.rolling(300).max() - mid
    G['range15'] = mid.rolling(900).max() - mid.rolling(900).min()
    evts, dernier = [], {}
    def cd(cle, t, m=15):
        if cle in dernier and (t - dernier[cle]).total_seconds() < m * 60: return True
        dernier[cle] = t; return False
    idx = G.index; bl, dh, zz, sp, rg = G.bounce_low.to_numpy(), G.drop_high.to_numpy(), G.z.to_numpy(), G.spread.to_numpy(), G.range15.to_numpy()
    haut15, bas15 = mid.rolling(900).max().to_numpy(), mid.rolling(900).min().to_numpy(); mv = mid.to_numpy()
    etat_c2 = {}
    for i in range(901, len(G) - 1):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(zz[i]) or sp[i] > 0.45: continue
        if zz[i] <= -1.0 and bl[i - 1] < 0.8 <= bl[i] and not cd('S1buy', t): evts.append({'time': t, 'side': 'buy', 'famille': 'S1'})
        if zz[i] >= 1.0 and dh[i - 1] < 0.8 <= dh[i] and not cd('S1sell', t): evts.append({'time': t, 'side': 'sell', 'famille': 'S1'})
        if mv[i] > haut15[i - 6] + 0.25 and mv[i - 5] > haut15[i - 6] and not cd('C1buy', t): evts.append({'time': t, 'side': 'buy', 'famille': 'C1'})
        if mv[i] < bas15[i - 6] - 0.25 and mv[i - 5] < bas15[i - 6] and not cd('C1sell', t): evts.append({'time': t, 'side': 'sell', 'famille': 'C1'})
        for s, cle in ((1, 'buy'), (-1, 'sell')):
            st = etat_c2.get(cle)
            if st is None:
                niveau = haut15[i - 1] if s > 0 else bas15[i - 1]
                if (s > 0 and mv[i] > niveau + 0.25) or (s < 0 and mv[i] < niveau - 0.25): etat_c2[cle] = {'niveau': niveau, 't0': t, 'pullback': False}
            else:
                niveau = st['niveau']
                if (t - st['t0']).total_seconds() > 120: etat_c2[cle] = None
                elif s > 0 and mv[i] <= niveau + 0.25: st['pullback'] = True
                elif s < 0 and mv[i] >= niveau - 0.25: st['pullback'] = True
                elif st['pullback'] and ((s > 0 and mv[i] >= niveau + 0.25) or (s < 0 and mv[i] <= niveau - 0.25)):
                    if not cd('C2' + cle, t): evts.append({'time': t, 'side': cle, 'famille': 'C2'})
                    etat_c2[cle] = None
    cl = (bars.close - bars.low) / (bars.high - bars.low).replace(0, np.nan)
    for t, b in bars.iterrows():
        entree = t + pd.Timedelta(minutes=1, seconds=5)
        if entree not in G.index or not (4 <= entree.hour < 20): continue
        if b.close < b.open and cl.loc[t] <= 0.15: evts.append({'time': entree, 'side': 'buy', 'famille': 'S3'})
        if b.close > b.open and cl.loc[t] >= 0.85: evts.append({'time': entree, 'side': 'sell', 'famille': 'S3'})
    E = pd.DataFrame(evts).rename(columns={'time': 'ts_candidate', 'side': 'side_candidate', 'famille': 'family'})
    mv60 = mid - mid.shift(60); rg60 = mid.rolling(60).max() - mid.rolling(60).min()
    burst, dern = [], {}
    m60, r60 = mv60.to_numpy(), rg60.to_numpy()
    for i in range(61, len(G)):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(m60[i]) or r60[i] < 3.0 or abs(m60[i]) < 2.0: continue
        cote = 'buy' if m60[i] > 0 else 'sell'
        if cote in dern and (t - dern[cote]).total_seconds() < 900: continue
        dern[cote] = t; burst.append({'ts_candidate': t, 'side_candidate': cote, 'family': 'BURST'})
    C = pd.concat([E, pd.DataFrame(burst)]).sort_values('ts_candidate')
    C = C[(C.ts_candidate.dt.hour >= 4) & (C.ts_candidate.dt.hour < 20)].reset_index(drop=True)
    C['candidate_id'] = ['EXT-%06d' % k for k in range(len(C))]
    X = calculer_features(G, C)
    C = pd.concat([C, X.drop(columns=['candidate_id'])], axis=1)
    C.to_csv(TMP / 'candidates_ext.csv', index=False)
    print(C.family.value_counts().to_dict(), '| total:', len(C), flush=True)
    C.assign(mois=C.ts_candidate.dt.strftime('%Y-%m')).groupby(['mois', 'family']).size().unstack(fill_value=0).to_csv(O / 'candidates_by_month.csv')
if __name__ == '__main__': main()
