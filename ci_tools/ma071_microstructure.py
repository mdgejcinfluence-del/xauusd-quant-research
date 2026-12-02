#!/usr/bin/env python3
"""MA-071: features microstructurelles tick sur fenetres
[T-60s, T) des 188 entrees + temoins preenregistres (spec
0d68288c...). Source unique: parquets HFM MA-048. Aucune
feature posterieure a l'entree. Calcul seulement: la
discrimination est faite hors CI sur les CSV produits."""
import glob, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/MA_071'); O.mkdir(parents=True, exist_ok=True)
def features_fenetre(ts, bid, ask):
    mid = (bid + ask) / 2; spread = ask - bid; n = len(ts)
    if n < 5: return None
    d = np.diff(mid); dt = np.diff(ts)
    chg = d[d != 0]
    seq_max, seq = 0, 0; prev = 0
    for v in chg:
        s = 1 if v > 0 else -1; seq = seq + 1 if s == prev else 1; prev = s; seq_max = max(seq_max, seq)
    moitie = ts[0] + 30
    pente = lambda duree: float(mid[ts >= ts[-1] - duree][-1] - mid[ts >= ts[-1] - duree][0]) if (ts >= ts[-1] - duree).sum() > 1 else 0.0
    return {'n_ticks': n, 'n_changements_mid': int((d != 0).sum()), 'n_cotations_repetees': int((d == 0).sum()),
            'ticks_par_s': round(n / 60, 2), 'dt_median_s': round(float(np.median(dt)), 3) if n > 1 else 60.0,
            'dt_std_s': round(float(np.std(dt)), 3) if n > 1 else 0.0,
            'ratio_freq_30s': round(float((ts >= moitie).sum() / max(1, (ts < moitie).sum())), 3),
            'spread_median': round(float(np.median(spread)), 3), 'spread_max': round(float(spread.max()), 3),
            'spread_std': round(float(np.std(spread)), 3), 'part_spread_sup_0_45': round(float((spread > 0.45).mean()), 3),
            'pente_mid_60s': round(float(mid[-1] - mid[0]), 3), 'pente_mid_10s': round(pente(10), 3), 'pente_mid_5s': round(pente(5), 3),
            'part_variations_positives': round(float((chg > 0).mean()), 3) if len(chg) else 0.5,
            'plus_longue_sequence_meme_sens': int(seq_max), 'vol_micro_somme_abs_dmid': round(float(np.abs(d).sum()), 3)}
def main():
    S = pd.read_csv('docs/checkpoints/MA_061/seed_three_groups.csv', parse_dates=['entry_time'])
    S['label'] = np.where(S.groupe == 'toujours_manque', 'invisible', 'detectable')
    entrees = [(r.basket_id, r.label, r.side, pd.Timestamp(r.entry_time)) for r in S.itertuples()]
    fichiers = sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet'))
    jours, temoins = {}, []
    for f in fichiers:
        d0 = pd.read_parquet(f, columns=['ts']); jours.setdefault(str(pd.to_datetime(d0.ts).min().date()), f)
    t_entrees = sorted(t for _, _, _, t in entrees)
    for jour, f in sorted(jours.items()):
        base = pd.Timestamp(jour)
        for hh in range(4, 20):
            for mm in (7, 37):
                t = base + pd.Timedelta(hours=hh, minutes=mm)
                if all(abs((t - te).total_seconds()) > 600 for te in t_entrees):
                    temoins.append((f'TEM-{jour}-{hh:02d}{mm:02d}', 'temoin', 'na', t))
    print('temoins generes:', len(temoins), flush=True)
    toutes = entrees + temoins
    par_jour = {}
    for ident, label, side, t in toutes: par_jour.setdefault(str((t - pd.Timedelta(seconds=60)).date()), []).append((ident, label, side, t))
    resultats, audit = [], []
    prec = None
    for jour in sorted(par_jour):
        f = jours.get(jour)
        if f is None: continue
        d = pd.read_parquet(f)
        ts_ns = pd.to_datetime(d.ts).astype('datetime64[ns]').to_numpy(); tsec = ts_ns.astype('int64') / 1e9
        bid, ask = d.bid.to_numpy(dtype=float), d.ask.to_numpy(dtype=float)
        if prec is not None:
            tsec = np.concatenate([prec[0], tsec]); bid = np.concatenate([prec[1], bid]); ask = np.concatenate([prec[2], ask])
        audit.append({'jour': jour, 'ticks': len(d), 'dt_min_s': round(float(np.min(np.diff(tsec))) if len(tsec) > 1 else None, 4),
                      'doublons_ts': int(len(tsec) - len(np.unique(tsec))), 'spread_negatif': int((ask - bid < 0).sum()),
                      'bid_nul': int((bid <= 0).sum())})
        for ident, label, side, t in par_jour[jour]:
            t0 = t.timestamp(); m = (tsec >= t0 - 60) & (tsec < t0)
            fx = features_fenetre(tsec[m], bid[m], ask[m]) if m.sum() >= 5 else None
            resultats.append({'id': ident, 'label': label, 'side': side, 't0': str(t),
                              'periode': 'dev' if t < pd.Timestamp('2026-11-01') else 'test',
                              'n_ticks_fenetre': int(m.sum()), 'exploitable': bool(fx), **(fx or {})})
        prec = (tsec[tsec < pd.Timestamp(jour).timestamp() + 86400][-200000:], bid[-200000:], ask[-200000:]) if len(tsec) else None
        print(jour, 'fenetres traitees', flush=True)
    R = pd.DataFrame(resultats)
    R.to_csv(O / 'MA071_MICROSTRUCTURE_FEATURES.csv', index=False)
    R[['id', 'label', 'side', 't0', 'periode', 'n_ticks_fenetre', 'exploitable']].to_csv(O / 'MA071_ENTRY_WINDOWS_MANIFEST.csv', index=False)
    pd.DataFrame(audit).to_csv(O / 'tick_audit_by_day.csv', index=False)
    print(R.groupby(['label', 'exploitable']).size().to_dict())
if __name__ == '__main__': main()
