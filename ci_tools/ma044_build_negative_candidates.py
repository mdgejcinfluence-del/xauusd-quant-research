#!/usr/bin/env python3
"""MA-044: candidats negatifs = signaux initiaux simules sans premiere
entree reelle a +-15 min dans le meme sens (meme journee)."""
import pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_044')
S = pd.read_csv(O / 'simulated_signals.csv', parse_dates=['time_utc'])
R = pd.read_csv(O / 'real_entry_features.csv', parse_dates=['open_utc'])
R = R[R.testable == True]
neg, pos = [], []
for _, s in S.iterrows():
    memes = R[(R.date == s.date) & (R.side == s.side)]
    ecarts = abs((memes.open_utc - s.time_utc).dt.total_seconds()) if len(memes) else pd.Series(dtype=float)
    if len(ecarts) and ecarts.min() <= 900: pos.append({**s, 'ecart_s': float(ecarts.min())})
    else: neg.append(s)
pd.DataFrame(neg).to_csv(O / 'negative_candidates.csv', index=False)
pd.DataFrame(pos).to_csv(O / 'matched_signals.csv', index=False)
print(f"signaux apparies: {len(pos)} | candidats negatifs: {len(neg)}")
