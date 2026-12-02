#!/usr/bin/env python3
"""Etapes 2-5 (spec 418fbf8c): photo de marche pre-entree des
seeds octobre/novembre + temoins, discrimination (regles figees
sur octobre), gestion apprise du releve, robot de rejeu sur
novembre (moteur MA-063 gele, parametres appris). Aucun futur:
indicateurs sur barres cloturees uniquement."""
import glob, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.linear_model import LogisticRegression
from ma063_replay_engine import rejouer_p
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003'); O.mkdir(parents=True, exist_ok=True)
FEAT = ['ret_5m_s', 'ret_15m_s', 'ret_60m_s', 'rsi_os_M5', 'rsi_os_M15', 'dist_ema20_M5_s', 'pente_ema20_M5_s',
        'dist_ema50_M5_s', 'atr15', 'boll_os', 'macd_hist_M5_s', 'pos_range_60m', 'pos_range_240m', 'spread',
        'vitesse_60s', 'heure', 'panier_ouvert', 'min_depuis_cloture']
def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))
def auc(y, x):
    y, x = np.asarray(y), np.asarray(x, dtype=float); m = ~np.isnan(x); y, x = y[m], x[m]
    if len(np.unique(y)) < 2: return np.nan
    r = pd.Series(x).rank().to_numpy()
    n1, n0 = y.sum(), len(y) - y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan

def main():
    # ---------- grille ticks -> barres M1 ----------
    morceaux = []
    for f in sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet')):
        d = pd.read_parquet(f)
        morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
    G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
    G.index = G.index.astype('datetime64[ns]')
    G['mid'] = (G.bid + G.ask) / 2; G['spread'] = G.ask - G.bid
    G.to_parquet('/tmp/grid1s.parquet')
    M1 = G.mid.resample('1min').agg(['first', 'max', 'min', 'last']); M1.columns = ['open', 'high', 'low', 'close']
    M1['spread'] = G.spread.resample('1min').median(); M1 = M1.dropna()
    M1.to_parquet('/tmp/bars_m1.parquet')
    print('barres M1:', len(M1), flush=True)
    def tf(tfmin):
        B = M1.close.resample(f'{tfmin}min').last().dropna()
        return B
    M5, M15 = tf(5), tf(15)
    ema20, ema50 = M5.ewm(span=20, adjust=False).mean(), M5.ewm(span=50, adjust=False).mean()
    rsi5, rsi15 = rsi(M5), rsi(M15)
    h15 = M1.high.resample('15min').max(); l15 = M1.low.resample('15min').min(); c15 = M1.close.resample('15min').last()
    tr = pd.concat([h15 - l15, (h15 - c15.shift()).abs(), (l15 - c15.shift()).abs()], axis=1).max(axis=1)
    atr15 = tr.ewm(alpha=1/14, adjust=False).mean()
    sma15, std15 = c15.rolling(20).mean(), c15.rolling(20).std()
    macd = M5.ewm(span=12, adjust=False).mean() - M5.ewm(span=26, adjust=False).mean(); macd_h = macd - macd.ewm(span=9, adjust=False).mean()
    hi60, lo60 = M1.high.rolling(60).max(), M1.low.rolling(60).min(); hi240, lo240 = M1.high.rolling(240).max(), M1.low.rolling(240).min()
    dmid = G.mid.diff().abs(); vit = dmid.rolling(60).sum()
    def echantillonner(serie, t, tf_s):
        idx = np.searchsorted(serie.index.astype('int64').to_numpy(), pd.Timestamp(t).value - tf_s * 10**9, side='right') - 1
        return float(serie.iloc[idx]) if idx >= 0 else np.nan
    def echantillonner_ns(serie, t):
        idx = np.searchsorted(serie.index.astype('int64').to_numpy(), pd.Timestamp(t).value, side='right') - 1
        return float(serie.iloc[idx]) if idx >= 0 else np.nan
    c = M1.close; ret = {k: c - c.shift(k) for k in (5, 15, 60)}
    # ---------- trades, paniers, etat du compte ----------
    T = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/trades_extraits.csv', parse_dates=['open', 'close']).sort_values('open')
    P = pd.read_csv('docs/checkpoints/RAPPORT_COPIEUR_2026/paniers_reconstruits.csv', parse_dates=['seed_time', 'close_last'])
    P = P[pd.to_datetime(P.seed_time) < pd.Timestamp('2026-12-01')].reset_index(drop=True)
    def etat_compte(t):
        ouvert = int(((T.open < t) & (T.close > t)).any())  # strictement avant t: le seed lui-meme est exclu (anti-fuite)
        avant = P[pd.to_datetime(P.close_last) <= t]
        return ouvert, (t - pd.to_datetime(avant.close_last).max()).total_seconds() / 60 if len(avant) else 9999.0
    def photo(t, side):
        s = 1 if side == 'buy' else -1
        r5 = echantillonner_ns(ret[5], t); r15 = echantillonner_ns(ret[15], t); r60 = echantillonner_ns(ret[60], t)
        px = echantillonner_ns(c, t)
        h60, l60 = echantillonner_ns(hi60, t), echantillonner_ns(lo60, t); h240, l240 = echantillonner_ns(hi240, t), echantillonner_ns(lo240, t)
        pos60 = (px - l60) / (h60 - l60) if h60 > l60 else np.nan; pos240 = (px - l240) / (h240 - l240) if h240 > l240 else np.nan
        if s < 0: pos60, pos240 = 1 - pos60, 1 - pos240
        a15 = echantillonner(atr15, t, 900)
        bb = (px - (echantillonner(sma15, t, 900) - 2 * echantillonner(std15, t, 900))) / a15 if s > 0 else (echantillonner(sma15, t, 900) + 2 * echantillonner(std15, t, 900) - px) / a15
        ouvert, depuis = etat_compte(t)
        return {'ret_5m_s': r5 * s, 'ret_15m_s': r15 * s, 'ret_60m_s': r60 * s,
                'rsi_os_M5': (100 - echantillonner(rsi5, t, 300)) if s > 0 else echantillonner(rsi5, t, 300),
                'rsi_os_M15': (100 - echantillonner(rsi15, t, 900)) if s > 0 else echantillonner(rsi15, t, 900),
                'dist_ema20_M5_s': (px - echantillonner(ema20, t, 300)) * s, 'pente_ema20_M5_s': echantillonner(ema20.diff(3), t, 300) * s,
                'dist_ema50_M5_s': (px - echantillonner(ema50, t, 300)) * s, 'atr15': a15, 'boll_os': bb,
                'macd_hist_M5_s': echantillonner(macd_h, t, 300) * s, 'pos_range_60m': pos60, 'pos_range_240m': pos240,
                'spread': echantillonner_ns(M1.spread, t), 'vitesse_60s': echantillonner_ns(vit, t),
                'heure': t.hour, 'panier_ouvert': ouvert, 'min_depuis_cloture': min(depuis, 9999.0)}
    seeds = [(pd.Timestamp(r.seed_time), r.side, 'seed') for r in P.itertuples()]
    lignes = []
    for t, side, lab in seeds:
        lignes.append({'t': t, 'side': side, 'label': lab, 'mois': t.strftime('%Y-%m'), **photo(t, side)})
    seed_times = sorted(t for t, _, _ in seeds)
    for mois, (d0, d1) in {'2026-10': ('2026-10-01', '2026-11-01'), '2026-11': ('2026-11-01', '2026-12-01')}.items():
        for t in pd.date_range(d0, d1, freq='15min', inclusive='left'):
            if not (4 <= t.hour < 20): continue
            if any(abs((t - st).total_seconds()) <= 900 for st in seed_times): continue
            for side in ('buy', 'sell'): lignes.append({'t': t, 'side': side, 'label': 'temoin', 'mois': mois, **photo(t, side)})
    F = pd.DataFrame(lignes); F.to_csv(O / 'photo_marche_seeds_temoins.csv', index=False)
    print('photos:', F.label.value_counts().to_dict(), flush=True)
    # ---------- Etape 3: discrimination octobre ----------
    oct_ = F[F.mois == '2026-10']; nov = F[F.mois == '2026-11']
    y_oct = (oct_.label == 'seed').astype(int)
    uni = pd.DataFrame([{'variable': c, 'auc_octobre': round(auc(y_oct, oct_[c]), 3),
                         'auc_novembre': round(auc((nov.label == 'seed').astype(int), nov[c]), 3),
                         'mediane_seeds_oct': round(oct_[oct_.label == 'seed'][c].median(), 3),
                         'mediane_temoins_oct': round(oct_[oct_.label == 'temoin'][c].median(), 3)} for c in FEAT])
    uni.to_csv(O / 'discrimination_univariee.csv', index=False); print(uni.to_string(), flush=True)
    arbre = DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, class_weight='balanced', random_state=4)
    arbre.fit(oct_[FEAT].fillna(oct_[FEAT].median()), y_oct)
    regle_txt = export_text(arbre, feature_names=FEAT)
    (O / 'regle_arbre_octobre.txt').write_text(regle_txt); print(regle_txt, flush=True)
    def eval_arbre(D):
        p = arbre.predict(D[FEAT].fillna(oct_[FEAT].median()))
        s_ = D.label == 'seed'
        return {'seeds_couvertes_pct': round(100 * p[s_].mean(), 1), 'fausses_entrees_temoins_pct': round(100 * p[~s_].mean(), 2), 'n_alertes': int(p.sum())}
    classiques = {}
    X = float(oct_[oct_.label == 'seed'].ret_15m_s.median())
    for nom, cond in [('mouvement_15m_contre', lambda D: D.ret_15m_s <= X), ('rsi_oversold_70', lambda D: D.rsi_os_M5 >= 70),
                      ('rebond_bas_range_60m', lambda D: D.pos_range_60m <= 0.1), ('apres_cloture_60min', lambda D: D.min_depuis_cloture <= 60)]:
        classiques[nom] = {}
        for lab, D in [('octobre', oct_), ('novembre', nov)]:
            p = cond(D); s_ = D.label == 'seed'
            classiques[nom][lab] = {'seeds_couvertes_pct': round(100 * p[s_].mean(), 1), 'fausses_entrees_temoins_pct': round(100 * p[~s_].mean(), 2)}
    res3 = {'arbre_octobre': eval_arbre(oct_), 'arbre_novembre': eval_arbre(nov), 'classiques': classiques,
            'seuil_mouvement_X_usd': X, 'n_seeds_oct': int((oct_.label == 'seed').sum()), 'n_seeds_nov': int((nov.label == 'seed').sum())}
    (O / 'etape3_resultats.json').write_text(json.dumps(res3, indent=1)); print(json.dumps(res3, indent=1), flush=True)
    # ---------- Etape 4: gestion apprise (octobre, releve seul) ----------
    T['basket_id'] = -1; en_cours = {}; bid = 0; paniers_idx = []
    for i, r in T.iterrows():
        if r.side in en_cours and r.open <= en_cours[r.side]['close_max']:
            en_cours[r.side]['idx'].append(i); en_cours[r.side]['close_max'] = max(en_cours[r.side]['close_max'], r.close)
        else:
            if r.side in en_cours: paniers_idx.append(en_cours[r.side])
            en_cours[r.side] = {'side': r.side, 'idx': [i], 'close_max': r.close}; bid += 1
        T.loc[i, 'basket_id'] = bid - 1 if False else en_cours[r.side].get('bid', bid)
    paniers_idx += list(en_cours.values())
    espacements, delais, edges = [], [], {}
    for p in paniers_idx:
        g = T.loc[p['idx']].sort_values('open')
        if g.open.iloc[0] >= pd.Timestamp('2026-11-01'): continue
        espacements += list(g.open_price.diff().abs().dropna()); delais += list((g.open.diff().dt.total_seconds() / 60).dropna())
        pm = (g.open_price * g.lots).sum() / g.lots.sum(); s = 1 if p['side'] == 'buy' else -1
        cle = '1' if len(g) == 1 else ('2-3' if len(g) <= 3 else '4+')
        edges.setdefault(cle, []).append(s * (g.close_price.iloc[0] - pm))
    params = {'espacement_median_usd': round(float(np.median(espacements)), 2), 'delai_median_min': round(float(np.median(delais)), 1),
              'max_positions_octobre': int(max(len(p['idx']) for p in paniers_idx)),
              'edges_sortie_par_profondeur': {k: round(float(np.median(v)), 2) for k, v in edges.items()},
              'n_paniers_octobre': len([p for p in paniers_idx if T.loc[p['idx']].open.min() < pd.Timestamp('2026-11-01')])}
    (O / 'gestion_apprise_octobre.json').write_text(json.dumps(params, indent=1)); print(params, flush=True)
    # ---------- Etape 5: robot novembre ----------
    G5 = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    bid_, ask_ = G5.bid.to_numpy(), G5.ask.to_numpy(); temps = G5.index; tsec = temps.astype('int64').to_numpy() // 10**9
    eg = params['edges_sortie_par_profondeur']
    cfg_base = {'grid': params['espacement_median_usd'], 'min_add_s': int(params['delai_median_min'] * 60),
                'max_pos': 10, 'edges': (eg.get('1', 1.5), eg.get('2-3', 1.2), eg.get('4+', 0.4)), 'hard': None, 'age_s': 86400, 'ajouts': True}
    minutes = pd.date_range('2026-11-01', '2026-12-01', freq='1min', inclusive='left')
    photo_cache = {}
    def photo_robot(t, side, ouvert_robot, depuis_robot):
        ph = photo(t, side); ph['panier_ouvert'] = ouvert_robot; ph['min_depuis_cloture'] = depuis_robot
        return ph
    def run_robot(facteur_grid=1.0, facteur_edge=1.0):
        cfg = {**cfg_base, 'grid': cfg_base['grid'] * facteur_grid, 'edges': tuple(e * facteur_edge for e in cfg_base['edges'])}
        fin_robot = {'buy': pd.Timestamp('2026-11-01'), 'sell': pd.Timestamp('2026-11-01')}; derniere_cloture = None; sorties = []
        for t in minutes:
            if not (4 <= t.hour < 20): continue
            for side in ('buy', 'sell'):
                ouvert_robot = int(any(fin_robot[c] > t for c in ('buy', 'sell')))
                depuis = (t - derniere_cloture).total_seconds() / 60 if derniere_cloture is not None else 9999.0
                ph = photo_robot(t, side, ouvert_robot, min(depuis, 9999.0))
                X = pd.DataFrame([ph])[FEAT].fillna(oct_[FEAT].median())
                if not int(arbre.predict(X)[0]): continue
                if fin_robot[side] > t: continue
                i0 = int(np.searchsorted(tsec, t.timestamp()))
                if i0 + 10 >= len(G5): continue
                res, _ = rejouer_p(bid_, ask_, tsec, temps, i0, 1 if side == 'buy' else -1, cfg)
                fin_robot[side] = pd.Timestamp(res['fin']); derniere_cloture = pd.Timestamp(res['fin'])
                sorties.append({'seed_robot': t, 'side': side, **res})
        return pd.DataFrame(sorties)
    ROB = run_robot(); ROB.to_csv(O / 'robot_novembre_paniers.csv', index=False)
    vrais = P[pd.to_datetime(P.seed_time) >= pd.Timestamp('2026-11-01')]
    retrouves = 0
    for r in vrais.itertuples():
        m = ROB[(ROB.side == r.side) & (abs((pd.to_datetime(ROB.seed_robot) - pd.Timestamp(r.seed_time)).dt.total_seconds()) <= 900)]
        retrouves += int(len(m) > 0)
    stab = {}
    for nom, fg, fe in [('grille_-20%', 0.8, 1.0), ('grille_+20%', 1.2, 1.0), ('edges_-20%', 1.0, 0.8), ('edges_+20%', 1.0, 1.2)]:
        S_ = run_robot(fg, fe); stab[nom] = {'paniers': len(S_), 'pnl_par_unite_total': round(float(S_.pnl_par_unite.sum()), 2) if len(S_) else 0.0}
    bilan = {'paniers_robot': len(ROB), 'pnl_par_unite_robot': round(float(ROB.pnl_par_unite.sum()), 2) if len(ROB) else 0.0,
             'vrais_paniers_novembre': len(vrais), 'vrais_retrouves_meme_sens_15min': retrouves,
             'pnl_par_unite_vrai_novembre': round(float(vrais.pnl_net.sum() / vrais.lots_total.sum() / 0.01), 2) if 'lots_total' in vrais else None,
             'stabilite': stab}
    (O / 'etape5_validation.json').write_text(json.dumps(bilan, indent=1, default=str)); print(json.dumps(bilan, indent=1, default=str), flush=True)
if __name__ == '__main__': main()
