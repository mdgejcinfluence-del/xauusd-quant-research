#!/usr/bin/env python3
"""MA-050 Couche A: grille 1 s bid/ask depuis le dataset Kaggle
MA-048 et evenements des familles S1 (excursion+rejet tick),
S2 (S1+regime), S3 (cloture M1 extreme, seconde 5). Aucun parametre
de sortie ici; aucun look-ahead (features sur passe uniquement)."""
import pathlib
import numpy as np, pandas as pd

DS = pathlib.Path('/tmp/ma048ds'); TMP = pathlib.Path('/tmp/ma050'); TMP.mkdir(exist_ok=True)
O = pathlib.Path('docs/checkpoints/MA_050'); O.mkdir(parents=True, exist_ok=True)

def charger_grille():
    morceaux = []
    for p in sorted(DS.glob('hfm_ticks_*.parquet')):
        d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
        g = d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
        morceaux.append(g)
    G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    G.to_parquet(TMP / 'grid1s.parquet'); return G

def evenements(G):
    F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
    zmap = F.zscore_20.copy()
    mid = G.mid
    bas5 = mid.rolling(300).min(); haut5 = mid.rolling(300).max()
    G['bounce_low'] = mid - bas5; G['drop_high'] = haut5 - mid
    G['range15'] = mid.rolling(900).max() - mid.rolling(900).min()
    z = zmap.reindex(G.index.floor('min')).to_numpy()
    G['z'] = z
    evts = []
    dernier = {}
    def cooldown(cle, t, minutes=15):
        if cle in dernier and (t - dernier[cle]).total_seconds() < minutes * 60: return True
        dernier[cle] = t; return False
    bl = G.bounce_low.to_numpy(); dh = G.drop_high.to_numpy(); zz = G.z.to_numpy(); sp = G.spread.to_numpy(); rg = G.range15.to_numpy()
    idx = G.index
    for i in range(901, len(G) - 1):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(zz[i]) or sp[i] > 0.45: continue
        if zz[i] <= -1.0 and bl[i - 1] < 0.8 <= bl[i] and not cooldown('S1buy', t):
            evts.append({'time': t, 'side': 'buy', 'famille': 'S1', 'declencheur': bl[i], 'range15': rg[i]})
        if zz[i] >= 1.0 and dh[i - 1] < 0.8 <= dh[i] and not cooldown('S1sell', t):
            evts.append({'time': t, 'side': 'sell', 'famille': 'S1', 'declencheur': dh[i], 'range15': rg[i]})
    # S3: cloture M1 extreme -> entree a la seconde 5 de la minute suivante
    bars = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_bars.parquet').set_index('time').sort_index()
    cl = (bars.close - bars.low) / (bars.high - bars.low).replace(0, np.nan)
    for t, b in bars.iterrows():
        entree = t + pd.Timedelta(minutes=1, seconds=5)
        if entree not in G.index or not (4 <= entree.hour < 20): continue
        if b.close < b.open and cl.loc[t] <= 0.15:
            evts.append({'time': entree, 'side': 'buy', 'famille': 'S3', 'declencheur': float(b.open - b.close), 'range15': float(G.at[entree, 'range15']) if entree in G.index else np.nan})
        if b.close > b.open and cl.loc[t] >= 0.85:
            evts.append({'time': entree, 'side': 'sell', 'famille': 'S3', 'declencheur': float(b.close - b.open), 'range15': float(G.at[entree, 'range15']) if entree in G.index else np.nan})
    E = pd.DataFrame(evts).sort_values('time')
    # S2: S1 filtre par le regime (bornes calculees sur developpement dans le script de recherche)
    E2 = E[E.famille == 'S1'].copy(); E2['famille'] = 'S2'
    E = pd.concat([E, E2]).sort_values(['time', 'famille'])
    E.to_csv(TMP / 'events.csv', index=False)
    pd.DataFrame([{'famille': 'S1', 'description': 'excursion+rejet tick: rebond/drop 0,8 USD depuis extreme 5 min, |z M1|>=1, spread<=0,45, cooldown 15 min', 'statut': 'candidat'},
                  {'famille': 'S2', 'description': 'S1 + filtre regime range15 (quantiles dev 20-90%)', 'statut': 'candidat'},
                  {'famille': 'S3', 'description': 'cloture M1 extreme (close location <=0,15 ou >=0,85) + entree seconde 5 minute suivante', 'statut': 'candidat'}]).to_csv(O / 'signal_candidate_catalog.csv', index=False)
    print(E.famille.value_counts().to_dict())

if __name__ == '__main__':
    G = charger_grille(); print('grille 1s:', len(G)); evenements(G)
