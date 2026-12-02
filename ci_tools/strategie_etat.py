#!/usr/bin/env python3
"""ETAT-REEL points 1,3,4,5 (spec 4d36b05b). Ticks CI. Anti-fuite:
etat a t = ouvertures < t, clotures <= t, prix <= t."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/SUIVI'); O.mkdir(parents=True, exist_ok=True)
def auc(y, x):
    y, x = np.asarray(y), np.asarray(x, dtype=float); m = ~np.isnan(x); y, x = y[m], x[m]
    if len(np.unique(y)) < 2 or y.sum() == 0 or y.sum() == len(y): return np.nan
    r = pd.Series(x).rank().to_numpy(); n1 = y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1)))
morceaux = []
for f in sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet')):
    d = pd.read_parquet(f)
    morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
G.index = G.index.astype('datetime64[ns]'); G['mid'] = (G.bid + G.ask) / 2
M1 = G.mid.resample('1min').last().dropna()
prix = M1.to_numpy(); midx = M1.index; mns = midx.astype('int64').to_numpy()
T = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/trades_extraits.csv', parse_dates=['open', 'close']).sort_values('open')
P = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/paniers_reconstruits.csv', parse_dates=['seed_time', 'open_last', 'close_last'])
P = P[P.seed_time < '2026-12-01'].sort_values('seed_time').reset_index(drop=True)
OPS = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/operations_balance.csv')
print('OPS colonnes:', list(OPS.columns), OPS.to_string(), flush=True)
# solde estime: operations (date, montant si dispo) + profits a la cloture
ops_ev = []
for r in OPS.itertuples():
    d = None; m = None
    for c in OPS.columns:
        v = getattr(r, c)
        if c.lower() in ('date', 'time', 'datetime') or 'date' in c.lower(): d = pd.to_datetime(v)
        if c.lower() in ('montant', 'amount', 'balance', 'somme', 'profit') or 'montant' in c.lower() or 'amount' in c.lower(): m = v
    if d is not None and m is not None: ops_ev.append((d, float(m)))
clotures_ev = [(r.close, float(r.profit)) for r in T.itertuples()]
def solde_estime(t):
    s = sum(m for d, m in ops_ev if d <= t) + sum(p for d, p in clotures_ev if d <= t)
    return s
def etat_reel(t, px):
    ouv = T[(T.open < t) & (T.close > t)]
    fl = float(sum((1 if s_ == 'buy' else -1) * (px - op) * lots * 100 for s_, op, lots in zip(ouv.side, ouv.open_price, ouv.lots)))
    paniers_ouv = int(P[(P.seed_time < t) & (P.close_last > t)].shape[0])
    avant = P[P.close_last <= t]
    depuis = (t - avant.close_last.max()).total_seconds() / 60 if len(avant) else 9999.0
    jour = P[(P.seed_time.dt.date == t.date()) & (P.seed_time < t)]
    pnl_jour = float(T[(T.close.dt.date == t.date()) & (T.close <= t)].profit.sum())
    return {'paniers_ouverts': paniers_ouv, 'positions_ouvertes': len(ouv), 'flottant_usd': round(fl, 2),
            'min_depuis_cloture': round(float(depuis), 1), 'paniers_aujourdhui': len(jour),
            'pnl_realise_jour_usd': round(pnl_jour, 2), 'solde_estime_usd': round(solde_estime(t), 2)}
def marche(t):
    i = np.searchsorted(mns, pd.Timestamp(t).value, side='right') - 1
    if i < 250: return None
    r240 = prix[i] - prix[i - 240]; s = 1 if r240 > 0 else -1
    return {'i': i, 'side_h4': 'buy' if s > 0 else 'sell', 's': s,
            'mvt30_contre': float(-s * (prix[i] - prix[i - 30])), 'mvt15_oriente': float(s * (prix[i] - prix[i - 15])),
            'mvt10_oriente': float(s * (prix[i] - prix[i - 10])), 'prix': float(prix[i])}
# ---------- cadre etat reel: minutes eligibles ----------
frames = {}
for lab, (d0, d1) in {'oct': ('2026-10-01', '2026-11-01'), 'nov': ('2026-11-01', '2026-12-01')}.items():
    seeds_mois = P[(P.seed_time >= d0) & (P.seed_time < d1)]
    seed_min = {(r.seed_time.floor('min'), r.side) for r in seeds_mois.itertuples()}
    rows = []
    for t in pd.date_range(d0, d1, freq='1min', inclusive='left'):
        if not (4 <= t.hour < 20): continue
        m = marche(t)
        if m is None: continue
        e = etat_reel(t, m['prix'])
        if e['positions_ouvertes'] > 0: continue  # eligible = libre
        est_seed = int(any((t == st) and m['side_h4'] == ss for st, ss in seed_min))
        # seed reelle a cette minute mais cote oppose a H4: la compter quand meme
        seed_any = int(any(t == st for st, _ in seed_min))
        rows.append({'t': t, **m, **e, 'seed_minute': seed_any, 'seed_meme_cadre': est_seed,
                     'regle_30_8_H4': int(m['mvt30_contre'] >= 8)})
    F = pd.DataFrame(rows); frames[lab] = F
    F.to_csv(O / f'point1_minutes_eligibles_{lab}.csv', index=False)
    print(lab, 'minutes eligibles:', len(F), 'seeds du mois:', int(F.seed_minute.sum()), flush=True)
res1 = {}
for lab, F in frames.items():
    base = F.seed_minute.mean()
    tir = F[F.regle_30_8_H4 == 1]
    # rappel/precision avec fenetre +-2 min autour des evenements (verrou 15 min)
    evts = list(tir.t); garde = []; last = None
    seeds_t = sorted(F[F.seed_minute == 1].t)
    for t in evts:
        if last is not None and (t - last).total_seconds() < 900: continue
        garde.append(t); last = t
    def match(ts_list, ev_list, cote_ok=True):
        return sum(any(abs((e - ts_).total_seconds()) <= 120 for e in ev_list) for ts_ in ts_list)
    # precision: evenement pres d'une seed du meme cote H4 (les seeds sont a 96% cote H4)
    tp_e = sum(any(abs((e - ts_).total_seconds()) <= 120 for ts_ in seeds_t) for e in garde)
    res1[lab] = {'minutes_eligibles': len(F), 'seeds': int(F.seed_minute.sum()),
                 'taux_base_par_minute': round(float(base), 4),
                 'taux_si_regle': round(float(tir.seed_minute.mean()), 4) if len(tir) else None,
                 'evenements_regle_verrou15': len(garde),
                 'precision_2min': round(tp_e / len(garde), 3) if garde else None,
                 'rappel_2min': round(match(seeds_t, garde) / len(seeds_t), 3) if seeds_t else None,
                 'p_seed_si_panier_ferme_depuis_15min': round(float(F[F.min_depuis_cloture <= 15].seed_minute.mean()), 4) if (F.min_depuis_cloture <= 15).any() else None,
                 'p_seed_si_panier_ferme_depuis_60min': round(float(F[F.min_depuis_cloture >= 60].seed_minute.mean()), 4) if (F.min_depuis_cloture >= 60).any() else None}
(O / 'point1_etat_reel.json').write_text(json.dumps(res1, indent=1)); print('P1 etat reel', res1, flush=True)
# ---------- POINT 3: declencheurs compte ----------
F = pd.concat(frames.values(), ignore_index=True); y = F.seed_minute.to_numpy()
p3 = {}
for c in ['min_depuis_cloture', 'pnl_realise_jour_usd', 'flottant_usd', 'solde_estime_usd', 'paniers_aujourdhui']:
    p3[c] = {'auc': round(auc(y, F[c]), 3), 'mediane_seeds': round(float(F[y == 1][c].median()), 2), 'mediane_minutes': round(float(F[c].median()), 2)}
p3['part_seeds_cloture_le_15min'] = round(float((F[y == 1].min_depuis_cloture <= 15).mean()), 3)
p3['part_minutes_cloture_le_15min'] = round(float((F.min_depuis_cloture <= 15).mean()), 3)
p3['part_seeds_cloture_le_60min'] = round(float((F[y == 1].min_depuis_cloture <= 60).mean()), 3)
p3['part_minutes_cloture_le_60min'] = round(float((F.min_depuis_cloture <= 60).mean()), 3)
p3['part_seeds_pnl_jour_positif'] = round(float((F[y == 1].pnl_realise_jour_usd > 0).mean()), 3)
p3['part_minutes_pnl_jour_positif'] = round(float((F.pnl_realise_jour_usd > 0).mean()), 3)
ratio = F.flottant_usd / F.solde_estime_usd.replace(0, np.nan)
p3['flottant_sur_solde'] = {'mediane_seeds': round(float(ratio[y == 1].median()), 4), 'mediane_minutes': round(float(ratio.median()), 4)}
seed_states = []
for r in P.itertuples():
    px = float(prix[np.searchsorted(mns, pd.Timestamp(r.seed_time).value, side='right') - 1])
    seed_states.append(etat_reel(r.seed_time, px))
SS = pd.DataFrame(seed_states)
p3['toutes_seeds'] = {'n': len(SS), 'part_panier_deja_ouvert': round(float((SS.positions_ouvertes > 0).mean()), 3),
                      'flottant_median_usd': round(float(SS.flottant_usd.median()), 2),
                      'flottant_p10_usd': round(float(SS.flottant_usd.quantile(0.1)), 2),
                      'solde_median_usd': round(float(SS.solde_estime_usd.median()), 0),
                      'part_flottant_negatif': round(float((SS.flottant_usd < 0).mean()), 3)}
(O / 'point3_declencheurs_compte.json').write_text(json.dumps(p3, indent=1, default=str)); print('P3 compte', p3, flush=True)
# ---------- POINT 2 reduit: BUY vs SELL (1 seule paire) ----------
# calcul direct par cote sur grille minute (mvt N recalcule)
rows2 = []
for cote, s in (('buy', 1), ('sell', -1)):
    seeds_c = sorted(P[P.side == cote].seed_time)
    for N in (5, 10, 15, 30):
        for X in (3, 5, 8):
            for lab, (d0, d1) in {'oct': ('2026-10-01', '2026-11-01'), 'nov': ('2026-11-01', '2026-12-01')}.items():
                Fr = frames[lab]; D = Fr[Fr.side_h4 == cote].copy()
                # mouvement contre sur N min: recalcule depuis prix minute
                mv = -s * (D.prix.to_numpy() - prix[np.searchsorted(mns, D.t.astype('int64').to_numpy(), side='right') - 1 - N])
                D = D.assign(mvN=mv); tir = D[D.mvN >= X]
                evts = []; last = None
                for t in tir.t:
                    if last is not None and (t - last).total_seconds() < 900: continue
                    evts.append(t); last = t
                st = [x for x in seeds_c if pd.Timestamp(d0) <= x < pd.Timestamp(d1)]
                tp_s = sum(any(abs((e - x).total_seconds()) <= 120 for e in evts) for x in st)
                tp_e = sum(any(abs((e - x).total_seconds()) <= 120 for x in st) for e in evts)
                rows2.append({'cote': cote, 'N': N, 'X': X, 'mois': lab, 'evenements': len(evts),
                              'precision': round(tp_e / len(evts), 3) if evts else 0, 'rappel': round(tp_s / len(st), 3) if st else 0})
R2 = pd.DataFrame(rows2); R2.to_csv(O / 'point2_buysell.csv', index=False)
print('P2 reduit (meilleur par cote, oct):', R2[R2.mois == 'oct'].sort_values('rappel', ascending=False).head(4).to_string(), flush=True)
# ---------- POINT 4: hasard conditionne ----------
G5 = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
bid_, ask_ = G5.bid.to_numpy(), G5.ask.to_numpy(); temps5 = G5.index; tsec5 = temps5.astype('int64').to_numpy() // 10**9
def rejouer(i0, s, grid=3.28, min_add_s=354, max_pos=10, edges=(1.52, 1.43, 0.86), age_s=86400):
    pos = [float(ask_[i0] if s > 0 else bid_[i0])]; dernier = tsec5[i0]; i = i0
    fin = min(len(bid_) - 1, i0 + age_s // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]; pm = float(np.mean(pos))
        if tsec5[i] - tsec5[i0] >= age_s: break
        e = edges[0] if len(pos) == 1 else (edges[1] if len(pos) <= 3 else edges[2])
        if s * (pxs - pm) >= e: break
        if len(pos) < max_pos:
            px_in = ask_[i] if s > 0 else bid_[i]; ec = (pos[-1] - px_in) if s > 0 else (px_in - pos[-1])
            if ec >= grid and tsec5[i] - dernier >= min_add_s: pos.append(float(px_in)); dernier = tsec5[i]
    pxs = bid_[i] if s > 0 else ask_[i]
    return float(sum(s * (pxs - p) for p in pos) / len(pos))
rng = np.random.default_rng(42)
pool = F[(F.mvt30_contre >= 4)].reset_index(drop=True)
tirages = pool.iloc[rng.choice(len(pool), size=min(1000, len(pool)), replace=False)]
res_tirage = []
for r in tirages.itertuples():
    i0 = int(np.searchsorted(tsec5, pd.Timestamp(r.t).timestamp()))
    if i0 + 10 < len(bid_): res_tirage.append(rejouer(i0, int(r.s)))
res_seed = []
for r in P.itertuples():
    i = np.searchsorted(mns, pd.Timestamp(r.seed_time).value, side='right') - 1
    m = marche(r.seed_time)
    i0 = int(np.searchsorted(tsec5, pd.Timestamp(r.seed_time).timestamp()))
    if i0 + 10 < len(bid_): res_seed.append(rejouer(i0, 1 if r.side == 'buy' else -1))
rt, rs = np.array(res_tirage), np.array(res_seed)
p4 = {'n_tirages': len(rt), 'n_seeds_rejouees': len(rs),
      'tirages_pnl_par_unite_median': round(float(np.median(rt)), 3), 'tirages_moyen': round(float(rt.mean()), 3), 'tirages_pct_gagnants': round(float((rt > 0).mean()), 3),
      'seeds_pnl_par_unite_median': round(float(np.median(rs)), 3), 'seeds_moyen': round(float(rs.mean()), 3), 'seeds_pct_gagnants': round(float((rs > 0).mean()), 3),
      'rang_median_seed_dans_tirages_pct': round(float((rt < np.median(rs)).mean() * 100), 1),
      'features': {'mvt15_seeds_median': round(float(F[F.seed_minute == 1].mvt15_oriente.median()), 2),
                   'mvt15_tirages_median': round(float(tirages.mvt15_oriente.median()), 2),
                   'mvt30_contre_seeds_median': round(float(F[F.seed_minute == 1].mvt30_contre.median()), 2),
                   'mvt30_contre_tirages_median': round(float(tirages.mvt30_contre.median()), 2)}}
(O / 'point4_hasard.json').write_text(json.dumps(p4, indent=1)); print('P4 hasard', p4, flush=True)
# ---------- POINT 5: protection copie ----------
table = {}
for d in (3, 5, 7, 10):
    for A in (10, 20, 30, 50):
        fl_unite = sum(-(A - 3.28 * k) for k in range(d) if A > 3.28 * k) + sum(0 for k in range(d) if A <= 3.28 * k)
        # positions ouvertes seulement si le prix a atteint leur niveau: profondeur effective
        eff = min(d, int(A // 3.28) + 1)
        fl = sum(-(A - 3.28 * k) for k in range(eff))
        table[f'{d}pos_-{A}usd'] = {'par_unite_001': round(fl, 1), 'lot_copieur_006': round(fl * 6, 0), 'lot_copieur_019': round(fl * 19, 0), 'positions_effectivement_ouvertes': eff}
longs = P[P.duree_min > 360].copy()
tests_coupe = []
for r in longs.itertuples():
    trades_p = T[T.open.between(r.seed_time, r.close_last)]
    seg = M1[(M1.index >= r.seed_time.floor('min')) & (M1.index <= r.close_last)]
    flots = []
    for t, px in seg.items():
        ouv = trades_p[(trades_p.open < t)]
        flots.append(sum((1 if s_ == 'buy' else -1) * (px - op) * lots * 100 for s_, op, lots in zip(ouv.side, ouv.open_price, ouv.lots)))
    flots = np.array(flots) if flots else np.array([0.0])
    solde0 = solde_estime(r.seed_time)
    ligne = {'basket_id': int(r.basket_id), 'side': r.side, 'n_positions': int(r.n_positions), 'duree_min': float(r.duree_min),
             'pnl_reel': float(r.pnl_net), 'pire_flottant_reel_usd': round(float(flots.min()), 1), 'solde_estime_au_seed': round(solde0, 0)}
    for pct in (5, 10):
        seuil = -pct / 100 * solde0
        coupe = np.where(flots <= seuil)[0]
        ligne[f'coupe_{pct}pct'] = ('coupe a ' + str(round(float(flots[coupe[0]]), 0)) + ' USD') if len(coupe) else 'jamais atteinte'
    tests_coupe.append(ligne)
p5 = {'table_flottant_theorique': table, 'paniers_longs_tests': tests_coupe}
(O / 'point5_protection.json').write_text(json.dumps(p5, indent=1, default=str)); print('P5', json.dumps(p5)[:1500], flush=True)
print('ETAT TERMINE', flush=True)
