#!/usr/bin/env python3
"""MA-045: features HFM M1 (anti-look-ahead: la barre de features est la
derniere entierement cloturee avant l'instant considere)."""
import pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_045')
def charger_features():
    bars = pd.read_parquet(O / 'hfm_m1_bars.parquet').set_index('time').sort_index()
    c = bars.close
    ema20 = c.ewm(span=20, adjust=False).mean(); ema60 = c.ewm(span=60, adjust=False).mean()
    diffs = c.diff()
    sig = diffs.rolling(60).std()
    F = pd.DataFrame(index=bars.index)
    F['close'] = c; F['open'] = bars.open; F['high'] = bars.high; F['low'] = bars.low
    F['ema_20'] = ema20; F['ema_60'] = ema60
    F['distance_to_ema_20'] = c - ema20; F['distance_to_ema_60'] = c - ema60
    F['zscore_20'] = (c - ema20) / sig; F['zscore_60'] = (c - ema60) / sig
    for k in (1, 2, 3, 5, 15): F[f'return_{k}m'] = c - c.shift(k)
    F['slope_1m'] = F['return_1m']; F['slope_3m'] = F['return_3m']
    F['acceleration_3m'] = F['return_3m'] - F['return_3m'].shift(3)
    F['rolling_low_10'] = bars.low.rolling(10).min(); F['rolling_high_10'] = bars.high.rolling(10).max()
    F['rolling_low_20'] = bars.low.rolling(20).min(); F['rolling_high_20'] = bars.high.rolling(20).max()
    low20 = bars.low.rolling(20).apply(lambda x: len(x) - 1 - int(np.argmin(x)), raw=True)
    high20 = bars.high.rolling(20).apply(lambda x: len(x) - 1 - int(np.argmax(x)), raw=True)
    F['bars_since_low_20'] = low20; F['bars_since_high_20'] = high20
    F['bar_range'] = bars.high - bars.low; F['body'] = bars.close - bars.open
    F['close_location'] = (bars.close - bars.low) / F['bar_range'].replace(0, np.nan)
    F['upper_wick_ratio'] = (bars.high - bars[['open', 'close']].max(axis=1)) / F['bar_range'].replace(0, np.nan)
    F['lower_wick_ratio'] = (bars[['open', 'close']].min(axis=1) - bars.low) / F['bar_range'].replace(0, np.nan)
    F['range_5m'] = bars.high.rolling(5).max() - bars.low.rolling(5).min()
    F['range_15m'] = bars.high.rolling(15).max() - bars.low.rolling(15).min()
    F['range_60m'] = bars.high.rolling(60).max() - bars.low.rolling(60).min()
    F['realized_vol_15m'] = diffs.rolling(15).std(); F['realized_vol_60m'] = sig
    F['tick_volume_1m'] = bars.tick_volume; F['tick_volume_15m'] = bars.tick_volume.rolling(15).sum()
    F['hour'] = bars.index.hour
    return F

if __name__ == '__main__':
    F = charger_features(); F.to_parquet(O / 'hfm_m1_features.parquet')
    print('features calculees:', F.shape)
