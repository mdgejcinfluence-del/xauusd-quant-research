#!/usr/bin/env python3
"""MA-068 Phases 2-3: grille HFM reelle, audit de chevauchement
(24-30 sept. 2026) et modele de spread HFM (par heure: mediane,
p75, p95). COMMISSION_UNKNOWN / SWAP_UNKNOWN: jamais inventes."""
import json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_068'); TMP = pathlib.Path('/tmp/ma068')
def main():
    morceaux = []
    for p in sorted(pathlib.Path('/tmp/ma048ds').glob('hfm_ticks_*.parquet')):
        d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
        morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
    H = pd.concat(morceaux).sort_index(); H = H[~H.index.duplicated(keep='last')]
    H['mid'] = (H.bid + H.ask) / 2; H['spread'] = H.ask - H.bid
    H.to_parquet(TMP / 'hfm_grid1s.parquet')
    modele = {int(hh): [round(float(x), 4) for x in (g.median(), g.quantile(.75), g.quantile(.95))] for hh, g in H.spread.groupby(H.index.hour)}
    (O / 'hfm_spread_model.json').write_text(json.dumps({'par_heure': modele, 'global': [round(float(x), 4) for x in (H.spread.median(), H.spread.quantile(.75), H.spread.quantile(.95))],
        'commission': 'COMMISSION_UNKNOWN', 'swap': 'SWAP_UNKNOWN'}, indent=1))
    pd.DataFrame([{'metrique': 'spread_hfm_mediane', 'valeur': float(H.spread.median())}, {'metrique': 'spread_hfm_p95', 'valeur': float(H.spread.quantile(.95))},
                  {'metrique': 'spread_hfm_moyenne', 'valeur': float(H.spread.mean())}]).to_csv(O / 'hfm_spread_stats.csv', index=False)
    E = pd.read_parquet(TMP / 'ext_grid_2026-09.parquet'); E['mid'] = (E.bid + E.ask) / 2; E['spread'] = E.ask - E.bid
    a, b = pd.Timestamp('2026-09-24 10:00'), pd.Timestamp('2026-09-30 23:59')
    J = E.loc[a:b, ['mid', 'spread']].join(H.loc[a:b, ['mid', 'spread']], lsuffix='_ext', rsuffix='_hfm', how='inner').dropna()
    d = J.mid_ext - J.mid_hfm
    r_ext = J.mid_ext.resample('1min').last().pct_change(); r_hfm = J.mid_hfm.resample('1min').last().pct_change()
    lags = {}
    for lag in range(-5, 6):
        x, y = r_ext, r_hfm.shift(lag); m = x.notna() & y.notna()
        lags[lag] = round(float(np.corrcoef(x[m], y[m])[0, 1]), 4) if m.sum() > 100 else None
    S = pd.DataFrame([
        {'metrique': 'secondes_communes', 'valeur': len(J)}, {'metrique': 'ecart_mid_mediane_ext_moins_hfm', 'valeur': round(float(d.median()), 4)},
        {'metrique': 'ecart_mid_moyenne', 'valeur': round(float(d.mean()), 4)}, {'metrique': 'ecart_abs_mediane', 'valeur': round(float(d.abs().median()), 4)},
        {'metrique': 'ecart_abs_p90', 'valeur': round(float(d.abs().quantile(.9)), 4)}, {'metrique': 'ecart_abs_p99', 'valeur': round(float(d.abs().quantile(.99)), 4)},
        {'metrique': 'spread_mediane_ext', 'valeur': round(float(J.spread_ext.median()), 4)}, {'metrique': 'spread_mediane_hfm', 'valeur': round(float(J.spread_hfm.median()), 4)},
        {'metrique': 'vol_1min_ext', 'valeur': round(float(r_ext.std()), 6)}, {'metrique': 'vol_1min_hfm', 'valeur': round(float(r_hfm.std()), 6)},
        {'metrique': 'meilleur_lag_minutes', 'valeur': max(lags, key=lambda k: lags[k] if lags[k] is not None else -9)},
        {'metrique': 'corr_lag0', 'valeur': lags[0]}, {'metrique': 'corr_meilleur_lag', 'valeur': max(v for v in lags.values() if v is not None)}])
    S.to_csv(O / 'overlap_stats.csv', index=False); print(S.to_string()); print('lags:', lags)
if __name__ == '__main__': main()
