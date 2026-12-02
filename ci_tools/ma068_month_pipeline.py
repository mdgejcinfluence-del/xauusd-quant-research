#!/usr/bin/env python3
"""MA-068 REPRISE idempotente par mois (apres timeouts des runs
sequentiels seq668): pour UN mois 2026: collecte Dukascopy
parallele bornee -> grille 1 s (empreinte SHA-256 archivee,
grille non stockee dans git) -> candidats familles MA-059
(formules inchangees, rechauffe 900 s en debut de mois) ->
rejeu sequentiel P1/A4/A5/A6 sur prix reconstruits R1
(mid externe +/- spread HFM par heure: central/prudent/
defavorable) avec le moteur gele MA-066. Aucun parametre
recalibre. Si le fichier de resultats du mois existe deja:
SKIP integral (aucun retraitement)."""
import concurrent.futures, hashlib, json, pathlib, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure
from ma059_build_entry_features import calculer_features
from ma066_cost_aware_allocation import rejouer
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_068'); O.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path('/tmp/ma068'); TMP.mkdir(exist_ok=True)
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
SCEN_F = [0, 0.005, 0.01, 0.02, 0.05]
MOIS = sys.argv[1]  # ex 2026-03

def log(*a): print(*a, flush=True)
def dl(h):
    for _ in range(2):
        try:
            d = telecharger_heure(h)
            if d is not None: return d
        except Exception: pass
        time.sleep(1)
    return None

def collecter():
    morceaux, inv = [], []
    for jour in pd.date_range(f'{MOIS}-01', periods=31, freq='D'):
        if jour.strftime('%Y-%m') != MOIS: continue
        heures = [jour + pd.Timedelta(hours=hh) for hh in range(24)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: res = list(ex.map(dl, heures))
        m = [d for d in res if d is not None and len(d)]
        if m:
            D = pd.concat(m); morceaux.append(D)
            inv.append({'jour': str(jour.date()), 'ticks': int(len(D)), 'heures_ok': len(m)})
        else: inv.append({'jour': str(jour.date()), 'ticks': 0, 'heures_ok': 0})
    D = pd.concat(morceaux).sort_values('ts')
    G = D.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    G = G[~G.index.duplicated(keep='last')]
    G.index = G.index.astype('datetime64[ns]')  # unite ns obligatoire (moteurs geles)
    p = TMP / 'grid.parquet'; G.to_parquet(p)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    pd.DataFrame(inv).assign(mois=MOIS, grille_secondes=len(G), grille_sha256=sha,
        source='Dukascopy datafeed XAUUSD .bi5 (bid/ask, UTC)').to_csv(O / f'inventory_{MOIS}.csv', index=False)
    log(MOIS, 'ticks:', int(sum(i['ticks'] for i in inv)), 'grille 1s:', len(G), 'sha:', sha[:12])
    return G

def modele_hfm():
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate(); u = api.config_values.get('username')
    dest = pathlib.Path('/tmp/ma048ds'); dest.mkdir(exist_ok=True)
    if not list(dest.glob('hfm_ticks_*.parquet')): api.dataset_download_files(f'{u}/ma048-hfm-ticks-v2', path=str(dest), unzip=True, quiet=True)
    morceaux = []
    for p in sorted(dest.glob('hfm_ticks_*.parquet')):
        d = pd.read_parquet(p); d['ts'] = pd.to_datetime(d.ts)
        morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
    H = pd.concat(morceaux).sort_index(); H = H[~H.index.duplicated(keep='last')]
    H['mid'] = (H.bid + H.ask) / 2; H['spread'] = H.ask - H.bid
    modele = {int(hh): [round(float(x), 4) for x in (g.median(), g.quantile(.75), g.quantile(.95))] for hh, g in H.spread.groupby(H.index.hour)}
    return H, modele

def chevauchement(G, H):
    E = G.copy(); E['mid'] = (E.bid + E.ask) / 2; E['spread'] = E.ask - E.bid
    a, b = pd.Timestamp('2026-09-24 10:00'), pd.Timestamp('2026-09-30 23:59')
    J = E.loc[a:b, ['mid', 'spread']].join(H.loc[a:b, ['mid', 'spread']], lsuffix='_ext', rsuffix='_hfm', how='inner').dropna()
    d = J.mid_ext - J.mid_hfm
    r_ext = J.mid_ext.resample('1min').last().pct_change(); r_hfm = J.mid_hfm.resample('1min').last().pct_change()
    # decalage horaire d'abord (fuseau serveur HFM contre UTC), mesure, jamais suppose
    corr_h = {}
    for dh in range(-4, 5):
        y = r_hfm.shift(60 * dh); m = r_ext.notna() & y.notna()
        corr_h[dh] = float(np.corrcoef(r_ext[m], y[m])[0, 1]) if m.sum() > 100 else -9
    dh_best = max(corr_h, key=corr_h.get)
    r_hfm_aligne = r_hfm.shift(60 * dh_best)
    lags = {}
    for lag in range(-5, 6):
        x, y = r_ext, r_hfm_aligne.shift(lag); m = x.notna() & y.notna()
        lags[lag] = round(float(np.corrcoef(x[m], y[m])[0, 1]), 4) if m.sum() > 100 else None
    S = pd.DataFrame([
        {'metrique': 'secondes_communes', 'valeur': len(J)}, {'metrique': 'ecart_mid_mediane_ext_moins_hfm', 'valeur': round(float(d.median()), 4)},
        {'metrique': 'ecart_mid_moyenne', 'valeur': round(float(d.mean()), 4)}, {'metrique': 'ecart_abs_mediane', 'valeur': round(float(d.abs().median()), 4)},
        {'metrique': 'ecart_abs_p90', 'valeur': round(float(d.abs().quantile(.9)), 4)}, {'metrique': 'ecart_abs_p99', 'valeur': round(float(d.abs().quantile(.99)), 4)},
        {'metrique': 'spread_mediane_ext', 'valeur': round(float(J.spread_ext.median()), 4)}, {'metrique': 'spread_mediane_hfm', 'valeur': round(float(J.spread_hfm.median()), 4)},
        {'metrique': 'vol_1min_ext', 'valeur': round(float(r_ext.std()), 6)}, {'metrique': 'vol_1min_hfm', 'valeur': round(float(r_hfm.std()), 6)},
        {'metrique': 'decalage_horaire_heures (hfm shift)', 'valeur': dh_best}, {'metrique': 'corr_apres_alignement_horaire', 'valeur': round(corr_h[dh_best], 4)},
        {'metrique': 'meilleur_lag_minutes', 'valeur': max(lags, key=lambda k: lags[k] if lags[k] is not None else -9)},
        {'metrique': 'corr_lag0', 'valeur': lags[0]}, {'metrique': 'corr_meilleur_lag', 'valeur': max(v for v in lags.values() if v is not None)}])
    S.to_csv(O / 'overlap_stats.csv', index=False)
    (O / 'hfm_spread_model.json').write_text(json.dumps({'par_heure': {str(k): v for k, v in modele_global.items()},
        'global': [round(float(x), 4) for x in (H.spread.median(), H.spread.quantile(.75), H.spread.quantile(.95))],
        'commission': 'COMMISSION_UNKNOWN', 'swap': 'SWAP_UNKNOWN'}, indent=1))
    pd.DataFrame([{'metrique': 'spread_hfm_mediane', 'valeur': float(H.spread.median())}, {'metrique': 'spread_hfm_p95', 'valeur': float(H.spread.quantile(.95))},
                  {'metrique': 'spread_hfm_moyenne', 'valeur': float(H.spread.mean())}]).to_csv(O / 'hfm_spread_stats.csv', index=False)
    log(S.to_string()); log('lags:', lags)

def candidats(G):
    G = G.copy(); G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    mid = G.mid
    bars = mid.resample('1min').agg(['first', 'max', 'min', 'last']).dropna(); bars.columns = ['open', 'high', 'low', 'close']
    c = bars.close; ema20 = c.ewm(span=20, adjust=False).mean(); sig = c.diff().rolling(60).std()
    G['z'] = ((c - ema20) / sig).reindex(G.index.floor('min')).to_numpy()
    G['bounce_low'] = mid - mid.rolling(300).min(); G['drop_high'] = mid.rolling(300).max() - mid
    evts, dernier = [], {}
    def cd(cle, t, m=15):
        if cle in dernier and (t - dernier[cle]).total_seconds() < m * 60: return True
        dernier[cle] = t; return False
    idx = G.index; bl, dh, zz, sp = G.bounce_low.to_numpy(), G.drop_high.to_numpy(), G.z.to_numpy(), G.spread.to_numpy()
    haut15, bas15 = mid.rolling(900).max().to_numpy(), mid.rolling(900).min().to_numpy(); mv = mid.to_numpy()
    etat_c2 = {}
    for i in range(901, len(G) - 1):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(zz[i]) or sp[i] > 0.45: continue
        if zz[i] <= -1.0 and bl[i - 1] < 0.8 <= bl[i] and not cd('S1buy', t): evts.append({'time': t, 'side': 'buy', 'famille': 'S1'})
        if zz[i] >= 1.0 and dh[i - 1] < 0.8 <= dh[i] and not cd('S1sell', t): evts.append({'time': t, 'side': 'sell', 'famille': 'S1'})
        if mv[i] > haut15[i - 6] + 0.25 and mv[i - 5] > haut15[i - 6] and not cd('C1buy', t): evts.append({'time': t, 'side': 'buy', 'famille': 'C1'})
        if mv[i] < bas15[i - 6] - 0.25 and mv[i - 5] < bas15[i - 6] and not cd('C1sell', t): evts.append({'time': t, 'side': 'sell', 'famille': 'C1'})
        for s, cle in ((1, 'buy'), (-1, 'sell')):
            st = etat_c2.get(cle)
            if st is None:
                niveau = haut15[i - 1] if s > 0 else bas15[i - 1]
                if (s > 0 and mv[i] > niveau + 0.25) or (s < 0 and mv[i] < niveau - 0.25): etat_c2[cle] = {'niveau': niveau, 't0': t, 'pullback': False}
            else:
                niveau = st['niveau']
                if (t - st['t0']).total_seconds() > 120: etat_c2[cle] = None
                elif s > 0 and mv[i] <= niveau + 0.25: st['pullback'] = True
                elif s < 0 and mv[i] >= niveau - 0.25: st['pullback'] = True
                elif st['pullback'] and ((s > 0 and mv[i] >= niveau + 0.25) or (s < 0 and mv[i] <= niveau - 0.25)):
                    if not cd('C2' + cle, t): evts.append({'time': t, 'side': cle, 'famille': 'C2'})
                    etat_c2[cle] = None
    cl = (bars.close - bars.low) / (bars.high - bars.low).replace(0, np.nan)
    for t, b in bars.iterrows():
        entree = t + pd.Timedelta(minutes=1, seconds=5)
        if entree not in G.index or not (4 <= entree.hour < 20): continue
        if b.close < b.open and cl.loc[t] <= 0.15: evts.append({'time': entree, 'side': 'buy', 'famille': 'S3'})
        if b.close > b.open and cl.loc[t] >= 0.85: evts.append({'time': entree, 'side': 'sell', 'famille': 'S3'})
    E = pd.DataFrame(evts).rename(columns={'time': 'ts_candidate', 'side': 'side_candidate', 'famille': 'family'})
    mv60 = mid - mid.shift(60); rg60 = mid.rolling(60).max() - mid.rolling(60).min()
    burst, dern = [], {}
    m60, r60 = mv60.to_numpy(), rg60.to_numpy()
    for i in range(61, len(G)):
        t = idx[i]
        if not (4 <= t.hour < 20) or np.isnan(m60[i]) or r60[i] < 3.0 or abs(m60[i]) < 2.0: continue
        cote = 'buy' if m60[i] > 0 else 'sell'
        if cote in dern and (t - dern[cote]).total_seconds() < 900: continue
        dern[cote] = t; burst.append({'ts_candidate': t, 'side_candidate': cote, 'family': 'BURST'})
    C = pd.concat([E, pd.DataFrame(burst)]).sort_values('ts_candidate')
    C = C[(C.ts_candidate.dt.hour >= 4) & (C.ts_candidate.dt.hour < 20)].reset_index(drop=True)
    C['candidate_id'] = [f'EXT-{MOIS[2:].replace("-", "")}-%05d' % k for k in range(len(C))]
    X = calculer_features(G, C)
    C = pd.concat([C, X.drop(columns=['candidate_id'])], axis=1)
    log('candidats:', len(C), C.family.value_counts().to_dict())
    return C

def arrivages(D, G):
    tsec = G.index.astype('int64').to_numpy() // 10**9; a = {}
    for idx, c in D.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 < len(G): a.setdefault(i, []).append((idx, c))
    return a

def main():
    global modele_global
    sortie = O / f'month_results_{MOIS}.csv'
    if sortie.exists(): log('SKIP mois deja archive:', MOIS); return
    G = collecter()
    H, modele_global = modele_hfm()
    if MOIS == '2026-09': chevauchement(G, H)
    C = candidats(G)
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT)
    dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    q1, q2 = np.quantile(m.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
    v1, v2 = dev.vol_15m.quantile([1/3, 2/3]).iloc[0], dev.vol_15m.quantile([1/3, 2/3]).iloc[1]
    spread_med = float(dev.spread.median())
    tab = pd.read_csv('docs/checkpoints/MA_066/dev_friction_table.csv')
    modes = {r.classe: ('MODE1' if r.friction_rupture_dev >= 0.01 else ('MODE2' if r.friction_rupture_dev >= 0.005 else 'MODE3')) for r in tab.itertuples()}
    C = C.dropna(subset=FEAT).reset_index(drop=True)
    sc = m.predict_proba((C[FEAT] - mu) / sd)[:, 1]
    C['classe'] = np.where(sc >= q2, 'haute', np.where(sc <= q1, 'faible', 'moyenne'))
    C['tercile_vol'] = np.where(C.vol_15m <= v1, 'basse', np.where(C.vol_15m <= v2, 'moyenne', 'elevee'))
    C.to_csv(O / f'candidates_{MOIS}.csv', index=False)
    g5base = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    fermes_tous, resultats = [], []
    for scen, k in [('central', 0), ('prudent', 1), ('defavorable', 2)]:
        g5 = g5base.copy(); mid5 = (g5.bid + g5.ask) / 2
        sp = pd.Series([modele_global[int(hh)][k] for hh in g5.index.hour], index=g5.index)
        g5['bid'] = mid5 - sp / 2; g5['ask'] = mid5 + sp / 2
        arr = arrivages(C, g5)
        for nom in ['P1', 'A4', 'A5', 'A6']:
            F, meta = rejouer(g5, arr, nom, spread_med, modes)
            if not len(F): continue
            F['scenario'] = scen; F['mois'] = MOIS; fermes_tous.append(F)
            pnl = F.pnl_usd; gp, gn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum(); posp = float((F.n_positions * F.w).sum())
            r = {'scenario': scen, 'mois': MOIS, 'politique': nom, 'candidats': len(C), 'paniers': len(F),
                 'pnl_brut_simule': meta['pnl'], 'pf': round(gp / gn, 3) if gn > 0 else None, 'max_dd': meta['max_dd'],
                 'positions_ponderees': round(posp, 1), 'friction_rupture': round(meta['pnl'] / posp, 4) if posp else None,
                 'ajouts_gagnants': meta['ajouts'], 'buy_pnl': round(F[F.side == 'buy'].pnl_usd.sum(), 2), 'sell_pnl': round(F[F.side == 'sell'].pnl_usd.sum(), 2),
                 'pire_panier': round(pnl.min(), 2), 'exposition_max': meta['max_exp'], 'refus': meta['refus']}
            for f in SCEN_F[1:]: r[f'pnl_net_f{f}'] = round(meta['pnl'] - f * posp, 2)
            resultats.append(r); log(r)
    pd.DataFrame(resultats).to_csv(sortie, index=False)
    if fermes_tous: pd.concat(fermes_tous).to_csv(O / f'closed_{MOIS}.csv.gz', index=False, compression='gzip')
    log('MOIS TERMINE:', MOIS)
if __name__ == '__main__': main()
