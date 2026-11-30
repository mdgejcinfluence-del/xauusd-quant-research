#!/usr/bin/env python3
"""MA-048 etape D/E: features tick des premieres entrees (sans
look-ahead: ticks strictement avant l'entree), signaux candidats tick
(condition M1 MA-045 a la bougie cloturee, puis premier rebond tick
>= seuil dans les 60 s suivantes, spread borne), negatifs associes."""
import pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_048'); DS = pathlib.Path('/tmp/ma048ds')
F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
_cache = {}
def charger_jour(cle):
    if cle not in _cache:
        _cache.clear(); p = DS / f'hfm_ticks_{cle}.parquet'
        d = pd.read_parquet(p) if p.exists() else None
        if d is not None:
            d['ts'] = pd.to_datetime(d.ts); d = d.sort_values('ts')
            d['mid_s'] = d.set_index('ts').mid.resample('1s').last().ffill()
        _cache[cle] = d
    return _cache[cle]

def fenetre(ts, minutes=6):
    d = charger_jour(str(ts.date()))
    if d is None: return None
    return d[(d.ts >= ts - pd.Timedelta(minutes=minutes)) & (d.ts < ts)]

def features_entree(r):
    w = fenetre(r.open_time_first)
    if w is None or not len(w): return None
    mid = w.set_index('ts').mid_s.dropna()
    if not len(mid): return None
    px = mid.iloc[-1]; s = 1 if r.side == 'buy' else -1
    def ret(sec):
        c = mid[mid.index <= mid.index[-1] - pd.Timedelta(seconds=sec)]
        return float(px - c.iloc[-1]) if len(c) else np.nan
    bas = mid.rolling('300s').min().iloc[-1]; haut = mid.rolling('300s').max().iloc[-1]
    return {'basket_id': r.basket_id, 'flow_id': r.flow_id, 'side': r.side, 'open_time_first': r.open_time_first,
            'spread_a_entree': float(w.spread.iloc[-1]), 'seconde_entree': r.open_time_first.second,
            'ret_5s_sens': s * ret(5), 'ret_30s_sens': s * ret(30), 'ret_180s_sens': s * ret(180),
            'rebond_depuis_extreme_5m': float(px - bas) if s > 0 else float(haut - px),
            'distance_extreme_5m': float(px - bas) if s > 0 else float(haut - px)}

def main():
    E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
    E.to_csv(O / 'tick_initial_entry_labels.csv', index=False)
    lignes = [f for _, r in E.iterrows() if (f := features_entree(r))]
    FT = pd.DataFrame(lignes); FT.to_csv(O / 'tick_feature_audit.csv', index=False)
    print('features tick:', len(FT), '/', len(E))
    # signaux candidats tick
    signaux = []
    for t, f in F.iterrows():
        if not (4 <= t.hour < 20) or pd.isna(f.zscore_20): continue
        for side, cond in [('buy', f.zscore_20 <= -1.6 and f.distance_to_ema_20 <= -2.5 and f.return_3m > 0),
                           ('sell', f.zscore_20 >= 1.6 and f.distance_to_ema_20 >= 2.5 and f.return_3m < 0)]:
            if not cond: continue
            debut = t + pd.Timedelta(minutes=1); d = charger_jour(str(debut.date()))
            if d is None: continue
            w = d[(d.ts >= debut) & (d.ts < debut + pd.Timedelta(seconds=60))]
            avant = d[(d.ts >= debut - pd.Timedelta(minutes=5)) & (d.ts < debut)]
            if not len(w) or not len(avant): continue
            bas, haut = avant.mid.min(), avant.mid.max()
            for _, tk in w.iterrows():
                rebond = (tk.mid - bas) if side == 'buy' else (haut - tk.mid)
                if rebond >= 0.5 and tk.spread <= 0.45:
                    signaux.append({'time': tk.ts, 'side': side, 'spread': tk.spread, 'rebond': rebond}); break
    S = pd.DataFrame(signaux); S.to_csv(O / 'tick_candidate_signals.csv', index=False)
    neg = [s_ for _, s_ in S.iterrows() if not len(E[(E.side == s_.side) & (abs((E.open_time_first - s_.time).dt.total_seconds()) <= 900)])]
    pd.DataFrame(neg).to_csv(O / 'tick_negative_candidates.csv', index=False)
    print('signaux tick:', len(S), '| negatifs:', len(neg))

if __name__ == '__main__': main()
