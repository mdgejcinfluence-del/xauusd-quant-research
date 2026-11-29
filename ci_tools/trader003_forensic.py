#!/usr/bin/env python3
"""MA-020 (gele seq575): anatomie contrastive — faux jumeaux apparies et
trajectoires T-30..T0, deux fenetres alignees (octobre UTC+3, novembre UTC+2)."""
import glob, json, pathlib
import numpy as np, pandas as pd

OUT = pathlib.Path('docs/checkpoints/TRADER_003_020'); (OUT / 'ENTRY_TIMELINES').mkdir(parents=True, exist_ok=True)
VARS = ['ret15_signe', 'ret30_signe', 'ret3_signe', 'dist_sma20_bp', 'dist_sma60_bp', 'rsi_extremite', 'dist_bande_bp', 'dist_extreme60_bp', 'ratio_vol_15_60', 'spread_bp']

def bars(pattern):
    dfs = []
    for f in sorted(glob.glob(pattern)):
        d = pd.read_parquet(f)
        low = {c.lower(): c for c in d.columns}
        ts_c = next(low[k] for k in ('ts', 'timestamp', 'timestamp_utc', 'time') if k in low)
        dfs.append(d.rename(columns={ts_c: 'ts', low['bid']: 'bid', low['ask']: 'ask'})[['ts', 'bid', 'ask']])
    df = pd.concat(dfs).sort_values('ts'); df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts')
    return ((df.bid + df.ask) / 2).resample('1min').last().dropna()

def series(px):
    ret = {h: (px / px.shift(h) - 1) * 10000 for h in (3, 15, 30)}
    sma20 = px.rolling(20).mean(); sma60 = px.rolling(60).mean()
    delta = px.diff(); gain = delta.clip(lower=0).rolling(14).mean(); loss = (-delta.clip(upper=0)).rolling(14).mean()
    rsi = 100 - 100 / (1 + gain / loss.replace(0, np.nan))
    return ret, sma20, sma60, rsi

def trajectoire(px, ret, rsi, i, d):
    """Variables de sequence T-30..T0 pour la direction candidate d."""
    ext = ((50 - rsi) if d > 0 else (rsi - 50))
    seg = ext.iloc[i-30:i+1]
    zone = seg > 10
    franch = int((zone.diff().fillna(False) & zone).sum())
    prem = np.where(zone.values)[0]
    r15 = d * ret[15].iloc[i-30:i+1]; r3 = d * ret[3].iloc[i-30:i+1]
    return {'duree_zone_extreme_min': float(zone.sum()), 'nb_franchissements_zone': franch,
            'temps_depuis_premier_contact_min': float(30 - prem[0]) if len(prem) else None,
            'repli_min_30min_bp': float(r15.min()), 'meilleur_retournement_3min_10min_bp': float(r3.iloc[-10:].max()),
            'ret3_actuel_bp': float(r3.iloc[-1])}

def main():
    resultats, anatomie, controles = {}, [], []
    for fenetre, pattern, reg_e, reg_n in (
        ('novembre', 'research/MA-EDGE-02/data/duka_2026-11-2*.parquet', 'docs/checkpoints/TRADER_003_017/ENTRY_DECISION_REGISTER.csv', 'docs/checkpoints/TRADER_003_017/NON_ENTRY_REGISTER.csv'),
        ('octobre', 'research/MA-EDGE-02/data/duka_2026-10-*.parquet', 'docs/checkpoints/TRADER_003_018/EXTENDED_ENTRY_REGISTER.csv', 'docs/checkpoints/TRADER_003_018/EXTENDED_NON_ENTRY_REGISTER.csv')):
        px = bars(pattern); ret, sma20, sma60, rsi = series(px)
        E = pd.read_csv(reg_e); N = pd.read_csv(reg_n)
        med = N[VARS].median(); iqr = (N[VARS].quantile(.75) - N[VARS].quantile(.25)).replace(0, 1)
        Ez = (E[VARS] - med) / iqr; Nz = (N[VARS] - med) / iqr
        pair_stats = []
        for k, (_, e) in enumerate(E.iterrows()):
            dist = np.sqrt(((Nz - Ez.iloc[k]) ** 2).sum(axis=1))
            t0 = pd.Timestamp(e['barre_utc'])
            dist[np.abs((pd.to_datetime(N['barre_utc']) - t0).dt.total_seconds()) < 1800] = np.inf
            jumeaux = dist.nsmallest(5)
            d = 1 if e['direction'] == 'buy' else -1
            i = px.index.get_loc(t0) if t0 in px.index else -1
            traj_e = trajectoire(px, ret, rsi, i, d) if i >= 61 else {}
            lignes_j = []
            for j, dd in jumeaux.items():
                n = N.loc[j]; tj = pd.Timestamp(n['barre_utc'])
                ij = px.index.get_loc(tj) if tj in px.index else -1
                dj = 1 if n['direction_candidate'] == 'buy' else -1
                tj_traj = trajectoire(px, ret, rsi, ij, dj) if ij >= 61 else {}
                lignes_j.append(tj_traj)
                controles.append({'fenetre': fenetre, 'entree': e['barre_utc'], 'jumeau': n['barre_utc'], 'distance_standardisee': float(dd),
                                  **{f'jumeau_{kk}': vv for kk, vv in tj_traj.items()}})
            anatomie.append({'fenetre': fenetre, 'barre_utc': e['barre_utc'], 'direction': e['direction'],
                             **{v: float(e[v]) for v in VARS}, **{f'traj_{kk}': vv for kk, vv in traj_e.items()},
                             'distance_jumeau_le_plus_proche': float(jumeaux.iloc[0]) if len(jumeaux) else None})
            (OUT / 'ENTRY_TIMELINES' / f"{fenetre}_{k+1:02d}.md").write_text(
                f"# Entree {fenetre} #{k+1} — {e['barre_utc']} UTC ({e['direction']})\n\n"
                f"Variables T0: " + ", ".join(f"{v}={float(e[v]):.1f}" for v in VARS) + "\n\n"
                f"Trajectoire T-30..T0: {json.dumps(traj_e, ensure_ascii=False)}\n\n"
                f"Jumeau le plus proche a distance standardisee {float(jumeaux.iloc[0]):.2f}; "
                f"trajectoires des 5 jumeaux dans MATCHED_CONTROLS.csv.\n")
            for cle in traj_e:
                vals = [l[cle] for l in lignes_j if l.get(cle) is not None]
                if vals and traj_e[cle] is not None:
                    pair_stats.append({'variable': cle, 'entree_plus_extreme_que_mediane_jumeaux': bool(traj_e[cle] >= np.median(vals)) if cle != 'repli_min_30min_bp' else bool(traj_e[cle] <= np.median(vals))})
        resultats[fenetre] = {'n_entrees': len(E), 'paires': pair_stats}
    pd.DataFrame(anatomie).to_csv(OUT / 'ENTRY_ANATOMY.csv', index=False)
    pd.DataFrame(controles).to_csv(OUT / 'MATCHED_CONTROLS.csv', index=False)
    agg = {}
    toutes = [p for v in resultats.values() for p in v['paires']]
    for cle in sorted({p['variable'] for p in toutes}):
        sel = [p for p in toutes if p['variable'] == cle]
        agg[cle] = {'n_paires': len(sel), 'part_entrees_plus_extremes': float(np.mean([p['entree_plus_extreme_que_mediane_jumeaux'] for p in sel]))}
    out = {'entrees_totales': len(anatomie), 'test_apparie_trajectoires': agg,
           'lecture': 'part ~0,5 = la trajectoire ne distingue pas l entree de ses jumeaux T0; nettement >0,5 = signature de sequence'}
    (OUT / 'FORENSIC_SUMMARY.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
