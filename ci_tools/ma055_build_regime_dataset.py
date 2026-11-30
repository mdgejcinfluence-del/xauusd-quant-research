#!/usr/bin/env python3
"""MA-055: dataset de regime par minute sur les 22 journees proxy
Dukascopy (bid/ask reels du proxy; couts HFM en sus dans la sonde).
Features calculees sur le passe uniquement."""
import pathlib
import numpy as np, pandas as pd
SRC = pathlib.Path('research/MA-EDGE-02/data')
O = pathlib.Path('docs/checkpoints/MA_055'); O.mkdir(parents=True, exist_ok=True)

def charger_jour(p):
    d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
    g = d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    return g

def features_minutes(g):
    mid = (g.bid + g.ask) / 2
    m1 = mid.resample('1min').last().dropna()
    ret = m1.diff()
    F = pd.DataFrame(index=m1.index)
    F['mid'] = m1
    F['trend_strength_60m'] = (m1 - m1.shift(60)).abs()
    F['directional_efficiency_60m'] = F['trend_strength_60m'] / ret.abs().rolling(60).sum()
    F['trend_strength_15m'] = (m1 - m1.shift(15)).abs()
    F['range_15m'] = m1.rolling(15).max() - m1.rolling(15).min()
    F['range_60m'] = m1.rolling(60).max() - m1.rolling(60).min()
    F['autocorr_1m_60'] = ret.rolling(60).apply(lambda x: pd.Series(x).autocorr(1) if pd.Series(x).std() > 0 else 0.0, raw=False)
    F['sign_flip_rate_60'] = (np.sign(ret) != np.sign(ret.shift(1))).rolling(60).mean()
    F['ema20'] = m1.ewm(span=20, adjust=False).mean()
    F['distance_ema20'] = m1 - F.ema20
    F['vol_percentile_expanding'] = F.range_15m.expanding(min_periods=120).rank(pct=True)
    F['spread_proxy'] = (g.ask - g.bid).resample('1min').median().reindex(m1.index).ffill()
    F['cost_range_ratio'] = 0.34 / F.range_15m  # spread HFM calibre / range
    F['hour'] = m1.index.hour
    F['jour'] = m1.index.date.astype(str)
    return F

if __name__ == '__main__':
    tous = []
    for p in sorted(SRC.glob('duka_2026-*.parquet')):
        g = charger_jour(p); F = features_minutes(g)
        F['fichier'] = p.name; tous.append(F)
        print(p.name, len(g), 'ticks/s ->', len(F), 'minutes')
    R = pd.concat(tous); R.to_csv(O / 'regime_minutes.csv')
    print('minutes de regime:', len(R), '| jours:', R.jour.nunique())
