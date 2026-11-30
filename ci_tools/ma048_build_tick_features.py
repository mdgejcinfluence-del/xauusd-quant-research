#!/usr/bin/env python3
"""MA-048 etape D/E (v2): features tick des premieres entrees et des
signaux negatifs (ticks strictement avant l'instant, sans look-ahead),
signaux candidats tick et negatifs. Series tick indexees par temps
pour des fenetres rapides."""
import json, pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_048'); DS = pathlib.Path('/tmp/ma048ds')
F = pd.read_parquet('docs/checkpoints/MA_045/hfm_m1_features.parquet')
_cache = {}
def charger_jour(cle):
    if cle not in _cache:
        _cache.clear(); p = DS / f'hfm_ticks_{cle}.parquet'
        d = pd.read_parquet(p) if p.exists() else None
        if d is not None:
            d['ts'] = pd.to_datetime(d.ts); d = d.sort_values('ts').set_index('ts')
        _cache[cle] = d
    return _cache[cle]

def features_a(ts, side):
    d = charger_jour(str(ts.date()))
    if d is None: return None
    w = d.loc[ts - pd.Timedelta(minutes=6):ts - pd.Timedelta(milliseconds=1)]
    if not len(w): return None
    mid = w.mid; px = mid.iloc[-1]; s = 1 if side == 'buy' else -1
    def ret(sec):
        c = mid[mid.index <= mid.index[-1] - pd.Timedelta(seconds=sec)]
        return float(px - c.iloc[-1]) if len(c) else np.nan
    bas = mid.rolling('300s').min().iloc[-1]; haut = mid.rolling('300s').max().iloc[-1]
    return {'spread': float(w.spread.iloc[-1]), 'seconde': ts.second,
            'ret_5s_sens': s * ret(5), 'ret_30s_sens': s * ret(30), 'ret_180s_sens': s * ret(180),
            'rebond_depuis_extreme_5m': float(px - bas) if s > 0 else float(haut - px),
            'updates_60s': int(len(w.loc[mid.index[-1] - pd.Timedelta(seconds=60):]))}

def main():
    E = pd.read_csv('docs/checkpoints/MA_045/hfm_m1_initial_entry_labels.csv', parse_dates=['open_time_first'])
    E.to_csv(O / 'tick_initial_entry_labels.csv', index=False)
    lignes = []
    for _, r in E.iterrows():
        f = features_a(r.open_time_first, r.side)
        if f: lignes.append({'basket_id': r.basket_id, 'flow_id': r.flow_id, 'side': r.side, 'open_time_first': r.open_time_first, **f})
    FT = pd.DataFrame(lignes); FT.to_csv(O / 'tick_feature_audit.csv', index=False)
    print('features tick:', len(FT), '/', len(E), flush=True)
    signaux = []
    for t, f in F.iterrows():
        if not (4 <= t.hour < 20) or pd.isna(f.zscore_20): continue
        for side, cond in [('buy', f.zscore_20 <= -1.6 and f.distance_to_ema_20 <= -2.5 and f.return_3m > 0),
                           ('sell', f.zscore_20 >= 1.6 and f.distance_to_ema_20 >= 2.5 and f.return_3m < 0)]:
            if not cond: continue
            debut = t + pd.Timedelta(minutes=1); d = charger_jour(str(debut.date()))
            if d is None: continue
            w = d.loc[debut:debut + pd.Timedelta(seconds=59)]
            avant = d.loc[debut - pd.Timedelta(minutes=5):debut - pd.Timedelta(milliseconds=1)]
            if not len(w) or not len(avant): continue
            bas, haut = avant.mid.min(), avant.mid.max()
            reb = (w.mid - bas) if side == 'buy' else (haut - w.mid)
            ok = w[(reb >= 0.5) & (w.spread <= 0.45)]
            if len(ok): signaux.append({'time': ok.index[0], 'side': side, 'spread': float(ok.spread.iloc[0]), 'rebond': float(reb.iloc[0] if hasattr(reb, 'iloc') else reb[0])})
    S = pd.DataFrame(signaux); S.to_csv(O / 'tick_candidate_signals.csv', index=False)
    neg_idx = [i for i, s_ in S.iterrows() if not len(E[(E.side == s_.side) & (abs((E.open_time_first - s_.time).dt.total_seconds()) <= 900)])]
    NEG = S.loc[neg_idx].copy(); NEG.to_csv(O / 'tick_negative_candidates.csv', index=False)
    print('signaux tick:', len(S), '| negatifs:', len(NEG), flush=True)
    comp = {}
    for nom, groupe in [('positifs', FT), ('negatifs', None)]:
        if groupe is None:
            lignes_n = []
            for _, s_ in NEG.iterrows():
                f = features_a(s_.time, s_.side)
                if f: lignes_n.append(f)
            groupe = pd.DataFrame(lignes_n); groupe.to_csv(O / 'tick_negative_features.csv', index=False)
        comp[nom] = groupe[['spread', 'seconde', 'ret_5s_sens', 'ret_30s_sens', 'ret_180s_sens', 'rebond_depuis_extreme_5m', 'updates_60s']].median().round(3).to_dict()
    (O / 'FEATURE_COMPARISON.json').write_text(json.dumps(comp, indent=1)); print(comp)

if __name__ == '__main__': main()
