#!/usr/bin/env python3
"""MA-065: allocation adaptative du capital sur replay sequentiel
(novembre 2026 DEJA LU, secondaire). Spec figee MA-065
(1582d972...). P0/P1 gelees non modifiees. Sizing = multiplicateur
borne w sur le panier unitaire MA-058/063; aucun capital HFM
invente. Ajouts gagnants (A4) distincts des renforcements
adverses de la grille P1 (inchanges). Profit capture (A5) =
breakeven apres atteinte de l'edge."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_065'); O.mkdir(parents=True, exist_ok=True)
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
REF = {'grid': 3.0, 'min_add_s': 300, 'max_pos': 10, 'edges': (1.6, 1.4, 0.3), 'hard': 35.0, 'age_s': 86400}
LC = {**REF, 'edges': (2.4, 2.0, 0.8), 'hard': 50.0}
def edge(n, cfg): return cfg['edges'][0] if n == 1 else (cfg['edges'][1] if n <= 3 else cfg['edges'][2])

def decision(nom, classe, tercile_vol, exposition):
    """Retourne (cfg, w, ajouts_gagnants, capture) ou None (refus)."""
    if nom == 'P0': return REF, 1.0, False, False
    base = None if classe == 'faible' else (LC if classe == 'haute' else REF)
    if base is None: return None
    if nom in ('P1', 'A0'): return base, 1.0, False, False
    wq = 2.0 if classe == 'haute' else 1.0
    wr = {'basse': 1.5, 'moyenne': 1.0, 'elevee': 0.5}[tercile_vol]
    if nom == 'A1': return base, wq, False, False
    if nom == 'A2': return base, wr, False, False
    w = min(2.5, (wq if nom != 'A2' else 1.0) * {'basse': 1.25, 'moyenne': 1.0, 'elevee': 0.5}[tercile_vol]) if nom in ('A3', 'A4', 'A5') else None
    if nom in ('A3', 'A4', 'A5'):
        if exposition >= 120: return None
        if classe == 'moyenne' and exposition >= 80: return None
        return base, w, nom in ('A4', 'A5'), nom == 'A5'
    raise ValueError(nom)

def main():
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT).reset_index(drop=True)
    devmask = pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')
    dev, test = T[devmask], T[~devmask].copy().sort_values('ts_candidate').reset_index(drop=True)
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    q1, q2 = np.quantile(m.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
    test['score'] = m.predict_proba((test[FEAT] - mu) / sd)[:, 1]
    test['classe'] = np.where(test.score >= q2, 'haute', np.where(test.score <= q1, 'faible', 'moyenne'))
    v1, v2 = dev.vol_15m.quantile([1/3, 2/3]).iloc[0], dev.vol_15m.quantile([1/3, 2/3]).iloc[1]
    test['tercile_vol'] = np.where(test.vol_15m <= v1, 'basse', np.where(test.vol_15m <= v2, 'moyenne', 'elevee'))
    test['regime'] = np.where((test.classe == 'faible') | (test.tercile_vol == 'elevee'), 'DEFAVORABLE',
                              np.where(test.classe == 'haute', 'NEUTRE', 'FAVORABLE'))
    spread_med_dev = float(dev.spread.median()); test['spread_ok'] = test.spread <= spread_med_dev
    test.to_csv(O / 'candidates_regime.csv', index=False)
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    G = G[G.index >= pd.Timestamp('2026-11-01')]
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index; tsec = temps.astype('int64').to_numpy() // 10**9
    arriv = {}
    for idx, c in test.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 < len(G): arriv.setdefault(i, []).append((idx, c))
    noms = ['P0', 'P1', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5']
    fermes_tous, resultats = [], {}
    for nom in noms:
        ouverts, fermes = [], []
        realise = 0.0; pic = 0.0; maxdd = 0.0; max_exp = 0.0; max_exp_buy = 0.0; max_exp_sell = 0.0; refus = 0; ajouts_gagnants = 0
        for i in range(len(G)):
            px_ask, px_bid = ask[i], bid[i]; restants = []
            for b in ouverts:
                s = b['s']; pxs = px_bid if s > 0 else px_ask; pm = float(np.mean(b['pos']))
                adv = -s * (pxs - pm); fav = s * (pxs - pm)
                b['mae'] = max(b['mae'], adv); b['mfe'] = max(b['mfe'], fav)
                if b['capture'] and b['mfe'] >= edge(len(b['pos']), b['cfg']): b['prot'] = True
                hard_eff = 0.0 if b.get('prot') else b['cfg']['hard']
                flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01 * b['w']
                motif = None
                if adv >= hard_eff: motif = 'BREAKEVEN' if b.get('prot') else 'HARD_STOP'
                elif tsec[i] - b['t0'] >= b['cfg']['age_s']: motif = 'AGE_MAX'
                elif fav >= edge(len(b['pos']), b['cfg']): motif = 'TARGET'
                if motif:
                    realise += flottant
                    fermes.append({'politique': nom, 'candidat': b['idx'], 'entree': b['debut'], 'sortie': temps[i],
                                   'side': 'buy' if s > 0 else 'sell', 'classe': b['classe'], 'regime': b['regime'],
                                   'w': b['w'], 'n_positions': len(b['pos']), 'ajouts_gagnants': b['ajg'],
                                   'pnl_usd': flottant, 'mfe_unite': b['mfe'], 'mae_unite': b['mae'], 'motif': motif,
                                   'duree_min': (tsec[i] - b['t0']) / 60})
                else:
                    if len(b['pos']) < b['cfg']['max_pos']:
                        px_in = px_ask if s > 0 else px_bid
                        ec = (b['pos'][-1] - px_in) if s > 0 else (px_in - b['pos'][-1])
                        if ec >= b['cfg']['grid'] and tsec[i] - b['dernier'] >= b['cfg']['min_add_s']:
                            b['pos'].append(float(px_in)); b['dernier'] = tsec[i]
                    if b['ajg_ok'] and b['ajg'] < 2 and fav >= 1.5 and tsec[i] - b['dernier'] >= 600:
                        b['pos'].append(float(px_ask if s > 0 else px_bid)); b['dernier'] = tsec[i]; b['ajg'] += 1; ajouts_gagnants += 1
                    restants.append(b)
            ouverts = restants
            exposition = sum(len(b['pos']) * b['w'] for b in ouverts)
            for idx, c in arriv.get(i, []):
                d = decision(nom, c.classe, c.tercile_vol, exposition)
                if d is None: refus += 1; continue
                cfg, w, ajg_ok, capture = d
                s = 1 if c.side_candidate == 'buy' else -1
                ouverts.append({'s': s, 'cfg': cfg, 'w': w, 'ajg_ok': ajg_ok, 'capture': capture, 'prot': False,
                                'pos': [float(px_ask if s > 0 else px_bid)], 'dernier': tsec[i], 't0': tsec[i],
                                'debut': temps[i], 'classe': c.classe, 'regime': c.regime, 'idx': idx, 'ajg': 0, 'mfe': 0.0, 'mae': 0.0})
                exposition += w
            flottant_total = realise + sum(sum(b['s'] * ((px_bid if b['s'] > 0 else px_ask) - p) for p in b['pos']) * 0.01 * b['w'] for b in ouverts)
            pic = max(pic, flottant_total); maxdd = min(maxdd, flottant_total - pic)
            exp_b = sum(len(b['pos']) * b['w'] for b in ouverts if b['s'] > 0); exp_s = sum(len(b['pos']) * b['w'] for b in ouverts if b['s'] < 0)
            max_exp = max(max_exp, exp_b + exp_s); max_exp_buy = max(max_exp_buy, exp_b); max_exp_sell = max(max_exp_sell, exp_s)
        for b in ouverts:
            s = b['s']; pxs = bid[-1] if s > 0 else ask[-1]
            flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01 * b['w']; realise += flottant
            fermes.append({'politique': nom, 'candidat': b['idx'], 'entree': b['debut'], 'sortie': temps[-1], 'side': 'buy' if s > 0 else 'sell',
                           'classe': b['classe'], 'regime': b['regime'], 'w': b['w'], 'n_positions': len(b['pos']), 'ajouts_gagnants': b['ajg'],
                           'pnl_usd': flottant, 'mfe_unite': b['mfe'], 'mae_unite': b['mae'], 'motif': 'FIN_DONNEES', 'duree_min': (tsec[-1] - b['t0']) / 60})
        F = pd.DataFrame(fermes); fermes_tous.append(F)
        pnl = F.pnl_usd; gp, gn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
        pos_pond = float((F.n_positions * F.w).sum())
        suite, pire_suite, courant = 0.0, 0.0, 0
        for v in pnl: courant, suite = (courant + 1, suite + v) if v < 0 else (0, 0.0); pire_suite = min(pire_suite, suite)
        top = pnl[pnl > 0].sort_values(ascending=False); part_top = float(top.head(max(1, len(top) // 10)).sum() / gp) if gp > 0 else 0.0
        r = {'candidats': len(test), 'refus': refus, 'paniers': len(F), 'pnl_brut_moteur': round(realise, 2),
             'esperance_par_candidat': round(realise / len(test), 5), 'pf': round(gp / gn, 3) if gn > 0 else None,
             'max_dd_equity': round(maxdd, 2), 'exposition_max_ponderee': max_exp, 'expo_max_buy': max_exp_buy, 'expo_max_sell': max_exp_sell,
             'hard_stop_pct': round((F.motif == 'HARD_STOP').mean() * 100, 2), 'pire_panier': round(pnl.min(), 2), 'pire_suite': round(pire_suite, 2),
             'positions_ponderees': round(pos_pond, 1), 'positions_par_panier': round(F.n_positions.mean(), 2),
             'friction_rupture_par_position': round(realise / pos_pond, 4) if pos_pond else None,
             'ajouts_gagnants': ajouts_gagnants, 'part_top10pct_gains': round(part_top, 3),
             'temps_expose_h': round(F.duree_min.sum() / 60, 1), 'buy_pnl': round(F[F.side == 'buy'].pnl_usd.sum(), 2), 'sell_pnl': round(F[F.side == 'sell'].pnl_usd.sum(), 2)}
        for f in [0.01, 0.02, 0.05]: r[f'pnl_net_f{f}'] = round(realise - f * pos_pond, 2)
        for cap in [500, 1000, 5000]: r[f'dd_pct_capital_{cap}'] = round(-maxdd / cap * 100, 1)
        resultats[nom] = r; print(nom, r, flush=True)
    pd.DataFrame(resultats).T.to_csv(O / 'allocation_comparison.csv')
    F = pd.concat(fermes_tous); F.to_csv(O / 'allocation_closed_baskets.csv', index=False)
    F['semaine'] = pd.to_datetime(F.sortie).dt.strftime('%Y-W%V')
    F.pivot_table(index='semaine', columns='politique', values='pnl_usd', aggfunc='sum').round(2).to_csv(O / 'allocation_weekly.csv')
    # Axe 1: rendement par regime (politique P1, par candidat refuse=0 via fusion candidats)
    P1 = F[F.politique == 'P1'][['candidat', 'pnl_usd', 'motif']]
    C = test.reset_index().rename(columns={'index': 'candidat'}).merge(P1, on='candidat', how='left')
    C['pnl_usd'] = C.pnl_usd.fillna(0.0)
    reg = C.groupby('regime').agg(candidats=('pnl_usd', 'size'), esperance=('pnl_usd', 'mean'), somme=('pnl_usd', 'sum'),
          hard_stop_pct=('motif', lambda x: round((x == 'HARD_STOP').mean() * 100, 2))).round(4)
    reg.to_csv(O / 'regime_performance.csv'); print(reg.to_string())
    # Axe 2: contribution marginale des confirmations (par candidat, base P1)
    conf = {}
    for nom_c, masque in [('C1_score_seul', pd.Series(True, index=C.index)), ('C2_+regime_non_defavorable', C.regime != 'DEFAVORABLE'),
                          ('C3_+spread_ok', (C.regime != 'DEFAVORABLE') & C.spread_ok)]:
        s = C[masque]; conf[nom_c] = {'candidats_retenus': int(masque.sum()), 'esperance_par_candidat_initial': round(C.pnl_usd.where(masque, 0.0).mean(), 5), 'somme': round(s.pnl_usd.sum(), 2)}
    pd.DataFrame(conf).T.to_csv(O / 'confirmation_marginal.csv'); print(conf)
if __name__ == '__main__': main()
