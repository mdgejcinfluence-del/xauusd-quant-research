#!/usr/bin/env python3
"""STRATEGIE-TRADER003-SUIVI points 1-5 (spec 31099625). Ticks HFM
CI uniquement. Aucun futur: toute valeur a t utilise <= t (etat du
compte: ouvertures strictement < t)."""
import glob, json, pathlib
import numpy as np, pandas as pd
from sklearn.tree import DecisionTreeClassifier
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/SUIVI'); O.mkdir(parents=True, exist_ok=True)
O0 = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003')
def auc(y, x):
    y, x = np.asarray(y), np.asarray(x, dtype=float); m = ~np.isnan(x); y, x = y[m], x[m]
    if len(np.unique(y)) < 2 or y.sum() == 0 or y.sum() == len(y): return np.nan
    r = pd.Series(x).rank().to_numpy(); n1 = y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1)))
def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))
# ---------- donnees ----------
morceaux = []
for f in sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet')):
    d = pd.read_parquet(f)
    morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
G.index = G.index.astype('datetime64[ns]')
G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
print('grille 1s:', len(G), flush=True)
M1 = G.mid.resample('1min').agg(['first', 'max', 'min', 'last']); M1.columns = ['open', 'high', 'low', 'close']
M1['spread'] = G.spread.resample('1min').median(); M1 = M1.dropna()
T = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/trades_extraits.csv', parse_dates=['open', 'close']).sort_values('open')
P = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/paniers_reconstruits.csv', parse_dates=['seed_time', 'open_last', 'close_last'])
P = P[P.seed_time < '2026-12-01'].sort_values('seed_time').reset_index(drop=True)
ON = P[(P.seed_time >= '2026-10-01')].reset_index(drop=True)  # oct+nov
mid = G.mid; midv = mid.to_numpy(); tns = G.index.astype('int64').to_numpy()
def at(t):  # dernier tick <= t
    i = np.searchsorted(tns, pd.Timestamp(t).value, side='right') - 1
    return i
def px_at(t):
    i = at(t); return float(midv[i]) if i >= 0 else np.nan
# ---------- POINT 1: contraintes + robot v2 ----------
ev = []
for r in ON.itertuples(): ev += [(r.seed_time, 1), (r.close_last, -1)]
ev.sort(key=lambda x: (x[0], x[1])); c = 0; mx = 0
for _, d in ev: c += d; mx = max(mx, c)
cd = pd.Series((ON.seed_time.values[1:] - ON.close_last.values[:-1]) / np.timedelta64(1, 'm'))
perday = ON.groupby(ON.seed_time.dt.date).size()
c1 = M1.close
def ret_min(t, n):
    i = c1.index.searchsorted(pd.Timestamp(t), side='right') - 2  # barre fermee avant la minute de t
    return float(c1.iloc[i] - c1.iloc[i - n]) if i - n >= 0 else np.nan
acc = {}
for H in (60, 240):
    ok = tot = 0
    for r in ON.itertuples():
        v = ret_min(r.seed_time, H)
        if np.isnan(v): continue
        tot += 1; ok += int((v > 0) == (r.side == 'buy'))
    acc[f'accord_tendance_H{H//60}'] = round(ok / tot, 3) if tot else None
p1 = {'n_paniers_oct_nov': len(ON), 'paniers_simultanes_max': int(mx),
      'cooldown_min_min': round(float(cd.min()), 1), 'cooldown_median_min': round(float(cd.median()), 1),
      'cooldown_pct_le_5min': round(float(100 * (cd <= 5).mean()), 1),
      'paniers_par_jour_median': float(perday.median()), 'paniers_par_jour_max': int(perday.max()),
      'part_secondes_0': round(float((ON.seed_time.dt.second == 0).mean()), 3),
      'part_minutes_mult5': round(float((ON.seed_time.dt.minute % 5 == 0).mean()), 3), **acc}
(O / 'point1_contraintes.json').write_text(json.dumps(p1, indent=1)); print('P1', p1, flush=True)
# arbre etape 5 retraine a l'identique (features barres closes)
FEAT = ['ret_5m_s', 'ret_15m_s', 'ret_60m_s', 'rsi_os_M5', 'rsi_os_M15', 'dist_ema20_M5_s', 'pente_ema20_M5_s',
        'dist_ema50_M5_s', 'atr15', 'boll_os', 'macd_hist_M5_s', 'pos_range_60m', 'pos_range_240m', 'spread',
        'vitesse_60s', 'heure', 'panier_ouvert', 'min_depuis_cloture']
M5c = M1.close.resample('5min').last().dropna(); M15c = M1.close.resample('15min').last().dropna()
ema20, ema50 = M5c.ewm(span=20, adjust=False).mean(), M5c.ewm(span=50, adjust=False).mean()
rsi5, rsi15 = rsi(M5c), rsi(M15c)
h15 = M1.high.resample('15min').max(); l15 = M1.low.resample('15min').min(); c15 = M1.close.resample('15min').last()
tr = pd.concat([h15 - l15, (h15 - c15.shift()).abs(), (l15 - c15.shift()).abs()], axis=1).max(axis=1)
atr15 = tr.ewm(alpha=1/14, adjust=False).mean(); sma15, std15 = c15.rolling(20).mean(), c15.rolling(20).std()
macd = M5c.ewm(span=12, adjust=False).mean() - M5c.ewm(span=26, adjust=False).mean(); macd_h = macd - macd.ewm(span=9, adjust=False).mean()
hi60, lo60 = M1.high.rolling(60).max(), M1.low.rolling(60).min(); hi240, lo240 = M1.high.rolling(240).max(), M1.low.rolling(240).min()
vit = G.mid.diff().abs().rolling(60).sum()
cc = M1.close; rets = {k: cc - cc.shift(k) for k in (5, 15, 60, 240)}
def samp(serie, t, lag_s=0):
    i = np.searchsorted(serie.index.astype('int64').to_numpy(), pd.Timestamp(t).value - lag_s * 10**9, side='right') - 1
    return float(serie.iloc[i]) if i >= 0 else np.nan
def photo(t, side, ouvert=0, depuis=9999.0):
    s = 1 if side == 'buy' else -1; px = samp(cc, t)
    h60, l60, h240, l240 = samp(hi60, t), samp(lo60, t), samp(hi240, t), samp(lo240, t)
    p60 = (px - l60) / (h60 - l60) if h60 > l60 else np.nan; p240 = (px - l240) / (h240 - l240) if h240 > l240 else np.nan
    if s < 0: p60, p240 = 1 - p60, 1 - p240
    a15 = samp(atr15, t, 900)
    bb = (px - (samp(sma15, t, 900) - 2 * samp(std15, t, 900))) / a15 if s > 0 else (samp(sma15, t, 900) + 2 * samp(std15, t, 900) - px) / a15
    return {'ret_5m_s': samp(rets[5], t) * s, 'ret_15m_s': samp(rets[15], t) * s, 'ret_60m_s': samp(rets[60], t) * s,
            'rsi_os_M5': (100 - samp(rsi5, t, 300)) if s > 0 else samp(rsi5, t, 300),
            'rsi_os_M15': (100 - samp(rsi15, t, 900)) if s > 0 else samp(rsi15, t, 900),
            'dist_ema20_M5_s': (px - samp(ema20, t, 300)) * s, 'pente_ema20_M5_s': samp(ema20.diff(3), t, 300) * s,
            'dist_ema50_M5_s': (px - samp(ema50, t, 300)) * s, 'atr15': a15, 'boll_os': bb,
            'macd_hist_M5_s': samp(macd_h, t, 300) * s, 'pos_range_60m': p60, 'pos_range_240m': p240,
            'spread': samp(M1.spread, t), 'vitesse_60s': samp(vit, t), 'heure': t.hour,
            'panier_ouvert': ouvert, 'min_depuis_cloture': depuis}
octP = ON[ON.seed_time < '2026-11-01']
lignes = []
for r in octP.itertuples():
    ouvert = int(((T.open < r.seed_time) & (T.close > r.seed_time)).any())
    lignes.append({'side': r.side, 'label': 1, **photo(r.seed_time, r.side, ouvert)})
seed_oct = sorted(octP.seed_time)
for t in pd.date_range('2026-10-01', '2026-11-01', freq='15min', inclusive='left'):
    if not (4 <= t.hour < 20) or any(abs((t - st).total_seconds()) <= 900 for st in seed_oct): continue
    for side in ('buy', 'sell'): lignes.append({'side': side, 'label': 0, **photo(t, side)})
F = pd.DataFrame(lignes); med = F[FEAT].median()
arbre = DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, class_weight='balanced', random_state=4)
arbre.fit(F[FEAT].fillna(med), F.label)
G5 = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
bid_, ask_ = G5.bid.to_numpy(), G5.ask.to_numpy(); temps5 = G5.index; tsec5 = temps5.astype('int64').to_numpy() // 10**9
def rejouer(i0, s, grid=3.28, min_add_s=354, max_pos=10, edges=(1.52, 1.43, 0.86), hard_usd=None, age_s=86400):
    pos = [float(ask_[i0] if s > 0 else bid_[i0])]; dernier = tsec5[i0]; dd = 0.0; i = i0
    fin = min(len(bid_) - 1, i0 + age_s // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]; pm = float(np.mean(pos))
        fl = sum(s * (pxs - p) for p in pos)
        dd = min(dd, fl)
        if hard_usd is not None and fl <= -hard_usd: break
        if tsec5[i] - tsec5[i0] >= age_s: break
        e = edges[0] if len(pos) == 1 else (edges[1] if len(pos) <= 3 else edges[2])
        if s * (pxs - pm) >= e: break
        if len(pos) < max_pos:
            px_in = ask_[i] if s > 0 else bid_[i]; ec = (pos[-1] - px_in) if s > 0 else (px_in - pos[-1])
            if ec >= grid and tsec5[i] - dernier >= min_add_s: pos.append(float(px_in)); dernier = tsec5[i]
    pxs = bid_[i] if s > 0 else ask_[i]
    return {'fin': temps5[i], 'n_positions': len(pos), 'pnl_par_unite': float(sum(s * (pxs - p) for p in pos) / len(pos)),
            'pire_flottant_par_unite': float(dd / len(pos)), 'pire_flottant_usd_lot001': float(dd)}
# robot v2 contraint, novembre
sorties = []; fin_robot = pd.Timestamp('2026-11-01'); derniere = None; par_jour = {}
for t in pd.date_range('2026-11-01', '2026-12-01', freq='1min', inclusive='left'):
    if not (4 <= t.hour < 20) or t < fin_robot: continue
    if par_jour.get(t.date(), 0) >= 9: continue
    for side in ('buy', 'sell'):
        s = 1 if side == 'buy' else -1
        if s * samp(rets[240], t) <= 0: continue  # filtre tendance H4 mesure point 1
        depuis = (t - derniere).total_seconds() / 60 if derniere is not None else 9999.0
        ph = photo(t, side, 0, min(depuis, 9999.0))
        if not int(arbre.predict(pd.DataFrame([ph])[FEAT].fillna(med))[0]): continue
        i0 = int(np.searchsorted(tsec5, t.timestamp()))
        if i0 + 10 >= len(bid_): continue
        res = rejouer(i0, s); fin_robot = pd.Timestamp(res['fin']); derniere = fin_robot
        par_jour[t.date()] = par_jour.get(t.date(), 0) + 1
        sorties.append({'seed_robot': t, 'side': side, **res}); break
ROB = pd.DataFrame(sorties); ROB.to_csv(O / 'point1_robot_v2_novembre.csv', index=False)
vrais = ON[ON.seed_time >= '2026-11-01']
retr = sum(int(len(ROB[(ROB.side == r.side) & (abs((pd.to_datetime(ROB.seed_robot) - r.seed_time).dt.total_seconds()) <= 900)]) > 0) for r in vrais.itertuples()) if len(ROB) else 0
p1['robot_v2'] = {'paniers_robot_novembre': len(ROB), 'vrais_paniers': len(vrais), 'retrouves_15min': int(retr),
                  'pnl_par_unite_total': round(float(ROB.pnl_par_unite.sum()), 2) if len(ROB) else 0.0,
                  'pire_flottant_usd_lot001': round(float(ROB.pire_flottant_usd_lot001.min()), 2) if len(ROB) else 0.0}
(O / 'point1_contraintes.json').write_text(json.dumps(p1, indent=1)); print('P1 robot v2', p1['robot_v2'], flush=True)
# ---------- POINT 2: features tick a la seconde ----------
lo60s = mid.rolling(3600).min(); hi60s = mid.rolling(3600).max(); vit60 = G.mid.diff().abs().rolling(60).sum()
def tick_photo(t, side):
    s = 1 if side == 'buy' else -1; i = at(t)
    if i < 3600: return None
    px = float(midv[i]); out = {'prix': px, 'spread': float(G.spread.iloc[i]), 'vitesse_60s': float(vit60.iloc[i])}
    for nom, sec in [('30s', 30), ('1m', 60), ('2m', 120), ('5m', 300), ('10m', 600)]:
        out[f'mvt_{nom}_oriente'] = s * (px - float(midv[i - sec]))
    out['dist_bas_60m_orientee'] = (px - float(lo60s.iloc[i])) if s > 0 else (float(hi60s.iloc[i]) - px)
    out['dist_haut_60m_orientee'] = (float(hi60s.iloc[i]) - px) if s > 0 else (px - float(lo60s.iloc[i]))
    for niv in (5, 10, 100):
        m = px % niv; out[f'dist_niveau_{niv}'] = float(min(m, niv - m))
    return out
rows = []
for r in ON.itertuples():
    ph = tick_photo(r.seed_time, r.side)
    if ph: rows.append({'t': r.seed_time, 'side': r.side, 'label': 'seed', 'mois': r.seed_time.strftime('%Y-%m'), **ph})
seed_times = sorted(ON.seed_time)
for mois, (d0, d1) in {'2026-10': ('2026-10-01', '2026-11-01'), '2026-11': ('2026-11-01', '2026-12-01')}.items():
    for t in pd.date_range(d0, d1, freq='15min', inclusive='left'):
        if not (4 <= t.hour < 20) or any(abs((t - st).total_seconds()) <= 900 for st in seed_times): continue
        for side in ('buy', 'sell'):
            ph = tick_photo(t, side)
            if ph: rows.append({'t': t, 'side': side, 'label': 'temoin', 'mois': mois, **ph})
FT = pd.DataFrame(rows); FT.to_csv(O / 'point2_features_tick.csv', index=False)
cols = [c for c in FT.columns if c not in ('t', 'side', 'label', 'mois', 'prix')]
uni2 = []
for c in cols:
    a = {}
    for mois in ('2026-10', '2026-11'):
        D = FT[FT.mois == mois]; a[mois] = round(auc((D.label == 'seed').astype(int), D[c]), 3)
    S = FT[FT.label == 'seed']; W = FT[FT.label == 'temoin']
    uni2.append({'variable': c, 'auc_oct': a['2026-10'], 'auc_nov': a['2026-11'],
                 'mediane_seeds': round(float(S[c].median()), 3), 'mediane_temoins': round(float(W[c].median()), 3)})
U2 = pd.DataFrame(uni2); U2.to_csv(O / 'point2_discrimination_tick.csv', index=False); print('P2', U2.to_string(), flush=True)
# ---------- POINT 3: recherche systematique de regles ----------
pmin = M1.close; minutes_idx = pmin.index
prix_m = pmin.to_numpy(); tmin_ns = minutes_idx.astype('int64').to_numpy()
def signaux(N, X, trend, cooldown_min, d0, d1):
    """Evenements (t, side) sur grille minute; verrou 15 min; jamais pendant un panier trader ouvert."""
    m = (minutes_idx >= d0) & (minutes_idx < d1) & (minutes_idx.hour >= 4) & (minutes_idx.hour < 20)
    idxs = np.where(m)[0]; evts = []; verrou = -1
    last_close = None
    closes = sorted(ON.close_last)
    for i in idxs:
        if i < max(N, 240) or i <= verrou: continue
        t = minutes_idx[i]
        if ((ON.seed_time <= t) & (ON.close_last > t)).any(): continue
        if cooldown_min:
            avant = [c for c in closes if c <= t]
            if avant and (t - max(avant)).total_seconds() / 60 < cooldown_min: continue
        for s, nom in ((1, 'buy'), (-1, 'sell')):
            if s * (prix_m[i] - prix_m[i - N]) <= -X and (not trend or s * (prix_m[i] - prix_m[i - 240]) > 0):
                evts.append((t, nom)); verrou = i + 15; break
    return evts
def score(evts, seeds_df):
    st = list(zip(seeds_df.seed_time, seeds_df.side)); utilise = set(); tp = 0
    for t, side in evts:
        for k, (ts_, ss) in enumerate(st):
            if ss == side and abs((t - ts_).total_seconds()) <= 120: tp += 1; utilise.add(k); break
    prec = tp / len(evts) if evts else 0.0; rap = len(utilise) / len(st) if st else 0.0
    f1 = 2 * prec * rap / (prec + rap) if prec + rap else 0.0
    return prec, rap, f1, len(utilise)
octS = ON[ON.seed_time < '2026-11-01']; novS = ON[ON.seed_time >= '2026-11-01']
res = []
for N in (2, 5, 10, 15, 30):
    for X in (2, 3, 4, 5, 6, 8, 10):
        for trend in (False, True):
            for cd_ in (0, 30):
                e = signaux(N, X, trend, cd_, '2026-10-01', '2026-11-01')
                pr, ra, f1, _ = score(e, octS)
                res.append({'N_min': N, 'X_usd': X, 'tendance_H4': trend, 'cooldown_min': cd_, 'n_evenements_oct': len(e),
                            'precision_oct': round(pr, 3), 'rappel_oct': round(ra, 3), 'f1_oct': round(f1, 3)})
R = pd.DataFrame(res).sort_values('f1_oct', ascending=False).reset_index(drop=True)
top10 = R.head(10).copy()
ev_nov = {}
for k, r in top10.iterrows():
    e = signaux(int(r.N_min), float(r.X_usd), bool(r.tendance_H4), int(r.cooldown_min), '2026-11-01', '2026-12-01')
    pr, ra, f1, _ = score(e, novS); ev_nov[k] = e
    top10.loc[k, ['n_evenements_nov', 'precision_nov', 'rappel_nov', 'f1_nov']] = [len(e), round(pr, 3), round(ra, 3), round(f1, 3)]
top10.to_csv(O / 'point3_top10_regles.csv', index=False); R.to_csv(O / 'point3_toutes_regles.csv', index=False)
print('P3 top10\n', top10.to_string(), flush=True)
# ---------- POINT 4: seeds ratees par l'union des top10 ----------
ev_all = {}
for lab, (d0, d1, S) in {'oct': ('2026-10-01', '2026-11-01', octS), 'nov': ('2026-11-01', '2026-12-01', novS)}.items():
    evs = []
    src = top10 if lab == 'nov' else R.sort_values('f1_oct', ascending=False).head(10)
    for _, r in (top10 if lab == 'nov' else top10).iterrows():
        evs += signaux(int(r.N_min), float(r.X_usd), bool(r.tendance_H4), int(r.cooldown_min), d0, d1)
    ev_all[lab] = evs
rows4 = []
for r in ON.itertuples():
    lab = 'oct' if r.seed_time < pd.Timestamp('2026-11-01') else 'nov'
    trouve = any(ss == r.side and abs((t - r.seed_time).total_seconds()) <= 120 for t, ss in ev_all[lab])
    ouvertes = T[(T.open < r.seed_time) & (T.close > r.seed_time)]
    px = px_at(r.seed_time)
    flottant = float(sum((1 if s_ == 'buy' else -1) * (px - op) * lots * 100 for s_, op, lots in zip(ouvertes.side, ouvertes.open_price, ouvertes.lots)))
    avant = ON[ON.close_last <= r.seed_time]
    rows4.append({'basket_id': r.basket_id, 'seed_time': r.seed_time, 'side': r.side, 'mois': lab, 'retrouvee': trouve,
                  'heure': r.seed_time.hour, 'jour_semaine': int(r.seed_time.weekday()), 'panier_deja_ouvert': int(len(ouvertes) > 0),
                  'flottant_copieur_usd_a_t': round(flottant, 2),
                  'min_depuis_cloture_prec': round((r.seed_time - avant.close_last.max()).total_seconds() / 60, 1) if len(avant) else None,
                  'tendance_H4_accord': int((ret_min(r.seed_time, 240) > 0) == (r.side == 'buy')),
                  'mvt15_oriente': round((1 if r.side == 'buy' else -1) * ret_min(r.seed_time, 15), 2)})
D4 = pd.DataFrame(rows4); D4.to_csv(O / 'point4_seeds_ratees.csv', index=False)
cmp4 = D4.groupby('retrouvee')[['heure', 'jour_semaine', 'panier_deja_ouvert', 'flottant_copieur_usd_a_t', 'min_depuis_cloture_prec', 'tendance_H4_accord', 'mvt15_oriente']].median(numeric_only=True)
p4 = {'n_seeds': len(D4), 'n_ratees_union_top10': int((~D4.retrouvee).sum()), 'comparaison_mediane': cmp4.round(2).to_dict()}
(O / 'point4_synthese.json').write_text(json.dumps(p4, indent=1, default=str)); print('P4', p4, flush=True)
# ---------- POINT 5: plan B ----------
best = top10.iloc[0]
def evenements_propres(d0, d1):
    N, X, trend = int(best.N_min), float(best.X_usd), bool(best.tendance_H4)
    m = (minutes_idx >= d0) & (minutes_idx < d1) & (minutes_idx.hour >= 4) & (minutes_idx.hour < 20)
    evts = []
    for i in np.where(m)[0]:
        if i < 240: continue
        for s, nom in ((1, 'buy'), (-1, 'sell')):
            if s * (prix_m[i] - prix_m[i - N]) <= -X and (not trend or s * (prix_m[i] - prix_m[i - 240]) > 0): evts.append((minutes_idx[i], s, nom)); break
    return evts
def run_planB(d0, d1, pct, max_pos, capital=5000.0):
    hard = pct / 100 * capital  # perte flottante totale du panier (lot 0,01 par position = 1 oz/position): flottant en USD
    sorties = []; libre = pd.Timestamp(d0)
    for t, s, nom in evenements_propres(d0, d1):
        if t < libre: continue
        i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
        if i0 + 10 >= len(bid_): continue
        res = rejouer(i0, s, max_pos=max_pos, hard_usd=hard)
        libre = pd.Timestamp(res['fin']); sorties.append({'seed': t, 'side': nom, **res})
    D = pd.DataFrame(sorties)
    return {'n_paniers': len(D), 'profit_par_unite_total': round(float(D.pnl_par_unite.sum()), 2) if len(D) else 0.0,
            'profit_usd_lot001_total': round(float((D.pnl_par_unite * D.n_positions).sum()), 2) if len(D) else 0.0,
            'pire_flottant_usd_lot001': round(float(D.pire_flottant_usd_lot001.min()), 2) if len(D) else 0.0,
            'pire_panier_par_unite': round(float(D.pnl_par_unite.min()), 2) if len(D) else 0.0}
grille = []
for pct in (3, 5, 10):
    for mp in (6, 10):
        grille.append({'pct_coupe': pct, 'max_pos': mp, 'octobre': run_planB('2026-10-01', '2026-11-01', pct, mp)})
print('P5 grille octobre', json.dumps(grille), flush=True)
choisi = max(grille, key=lambda g: (g['octobre']['profit_usd_lot001_total'], g['octobre']['pire_flottant_usd_lot001']))
novB = run_planB('2026-11-01', '2026-12-01', choisi['pct_coupe'], choisi['max_pos'])
p5 = {'regle_entree': {'N_min': int(best.N_min), 'X_usd': float(best.X_usd), 'tendance_H4': bool(best.tendance_H4)},
      'capital_scenario_usd': 5000, 'grille_octobre': grille, 'parametres_choisis_octobre': {'pct_coupe': choisi['pct_coupe'], 'max_pos': choisi['max_pos']},
      'novembre': novB}
(O / 'point5_planB.json').write_text(json.dumps(p5, indent=1, default=str)); print('P5', json.dumps(p5), flush=True)
print('SUIVI TERMINE', flush=True)
