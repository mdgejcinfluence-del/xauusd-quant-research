#!/usr/bin/env python3
"""MA-044: features a l'entree (proxy Dukascopy, barres M1) pour les
premieres entrees reelles testables et pour les signaux initiaux du
moteur MA-043 rejoue sur les memes journees. Aucun futur utilise:
chaque feature n'emploie que les barres <= barre d'entree."""
import glob, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from ma043_engine import simuler_dca, CFG

O = pathlib.Path('docs/checkpoints/MA_044')
E = pd.read_csv(O / 'real_initial_entries.csv', parse_dates=['open_time_first_serveur'])
def decalage(d): return 3 if d <= pd.Timestamp('2026-10-25') else 2
E['open_utc'] = [t - pd.Timedelta(hours=decalage(t)) for t in E.open_time_first_serveur]
E['date'] = E.open_utc.dt.strftime('%Y-%m-%d')

def features(bars, i):
    mid = bars['mid'].to_numpy(); bid = bars['bid'].to_numpy(); ask = bars['ask'].to_numpy()
    ema20 = pd.Series(mid).ewm(span=20, adjust=False).mean().to_numpy()
    ema60 = pd.Series(mid).ewm(span=60, adjust=False).mean().to_numpy()
    diffs = pd.Series(mid).diff()
    sig60 = diffs.rolling(60).std().to_numpy(); sig15 = diffs.rolling(15).std().to_numpy()
    f = {'return_1m_usd': mid[i] - mid[i-1], 'return_3m_usd': mid[i] - mid[i-3],
         'return_5m_usd': mid[i] - mid[i-5], 'return_15m_usd': mid[i] - mid[i-15],
         'distance_to_ema_20m_usd': mid[i] - ema20[i], 'distance_to_ema_60m_usd': mid[i] - ema60[i],
         'zscore_20m': (mid[i] - ema20[i]) / max(sig60[i], 1e-9), 'zscore_60m': (mid[i] - ema60[i]) / max(sig60[i], 1e-9),
         'realized_vol_15m_usd': sig15[i], 'realized_vol_60m_usd': sig60[i],
         'range_15m_usd': mid[max(0, i-15):i+1].max() - mid[max(0, i-15):i+1].min(),
         'range_60m_usd': mid[max(0, i-60):i+1].max() - mid[max(0, i-60):i+1].min(),
         'spread_usd': ask[i] - bid[i], 'slope_3m_usd': mid[i] - mid[i-3],
         'acceleration_usd': (mid[i] - mid[i-3]) - (mid[i-3] - mid[i-6]),
         'last_3m_range_usd': mid[i-3:i+1].max() - mid[i-3:i+1].min(),
         'last_5m_range_usd': mid[i-5:i+1].max() - mid[i-5:i+1].min(),
         'new_high_20m': bool(mid[i] >= mid[max(0, i-20):i+1].max()), 'new_low_20m': bool(mid[i] <= mid[max(0, i-20):i+1].min()),
         'local_high_low_distance_usd': mid[max(0, i-20):i+1].max() - mid[max(0, i-20):i+1].min(),
         'heure_serveur': (bars.index[i].hour + (3 if bars.index[i] <= pd.Timestamp('2026-10-25') else 2)) % 24}
    return f

lignes_reelles, lignes_signaux, lignes_ret, couverture = [], [], [], {}
for fichier in sorted(glob.glob('research/MA-EDGE-02/data/duka_2026-*.parquet')):
    df = pd.read_parquet(fichier); df['ts'] = pd.to_datetime(df.ts)
    bars = pd.DataFrame({'bid': df.set_index('ts').bid.resample('1min').last(),
                         'ask': df.set_index('ts').ask.resample('1min').last()}).dropna()
    bars['mid'] = (bars.bid + bars.ask) / 2
    jour = str(bars.index[0].date()); couverture[jour] = len(bars)
    cfg = dict(CFG); cfg['decalage_serveur_h'] = 3 if bars.index[0] <= pd.Timestamp('2026-10-25') else 2
    _, logs = simuler_dca(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, cfg=cfg)
    idx = {t: i for i, t in enumerate(bars.index)}
    for l in logs:
        if l['action'] != 'open': continue
        t = pd.Timestamp(l['time']); i = idx[t]
        if i < 61: continue
        lignes_signaux.append({'time_utc': t, 'date': jour, 'side': 'buy' if l['side'] > 0 else 'sell', **features(bars, i)})
    reels = E[E.date == jour]
    for _, r in reels.iterrows():
        t = r.open_utc.floor('min')
        if t not in idx: 
            lignes_reelles.append({'basket_id': r.basket_id, 'testable': False}); continue
        i = idx[t]
        if i < 61:
            lignes_reelles.append({'basket_id': r.basket_id, 'testable': False}); continue
        lignes_reelles.append({'basket_id': r.basket_id, 'flow_id': r.flow_id, 'side': r.side,
                               'open_utc': r.open_utc, 'date': jour, 'n_positions_final': r.n_positions_final,
                               'basket_depth_class': r.basket_depth_class, 'testable': True, **features(bars, i)})
    # Trigger candidat RETOURNEMENT (hypothese 2 de la mission): meme
    # sur-extension que MA-043 mais retournement 3m deja engage, cooldown 30 min.
    dernier = {}
    for i in range(61, len(bars)):
        f = features(bars, i)
        for side, cond in [('buy', f['zscore_20m'] <= -1.6 and f['distance_to_ema_20m_usd'] <= -2.5 and f['return_3m_usd'] > 0),
                           ('sell', f['zscore_20m'] >= 1.6 and f['distance_to_ema_20m_usd'] >= 2.5 and f['return_3m_usd'] < 0)]:
            if cond and 4 <= f['heure_serveur'] < 20 and f['spread_usd'] <= 1.0:
                if dernier.get(side) is None or (bars.index[i] - dernier[side]).total_seconds() >= 1800:
                    lignes_ret.append({'time_utc': bars.index[i], 'date': jour, 'side': side, **f}); dernier[side] = bars.index[i]
R = pd.DataFrame(lignes_reelles); S = pd.DataFrame(lignes_signaux)
R.to_csv(O / 'real_entry_features.csv', index=False); S.to_csv(O / 'simulated_signals.csv', index=False)
pd.DataFrame(lignes_ret).to_csv(O / 'reversal_signals.csv', index=False)
print('signaux retournement:', len(lignes_ret))
(O / 'COVERAGE.json').write_text(json.dumps({'jours': couverture,
    'entrees_reelles_testables': int((R.testable == True).sum()) if len(R) else 0,
    'signaux_simules': len(S)}, indent=1))
print(f"entrees testables: {(R.testable == True).sum()}/{len(E)} | signaux simules sur memes jours: {len(S)}")
if len(R):
    T_ = R[R.testable == True]
    print(T_.groupby('side')[['return_3m_usd', 'zscore_20m', 'distance_to_ema_20m_usd', 'realized_vol_60m_usd', 'spread_usd']].median().round(3))
