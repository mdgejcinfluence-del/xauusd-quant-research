#!/usr/bin/env python3
"""MA-066: intelligence des couts et scaling adaptatif. Spec figee
170dd6ed... P1 et A4 gelees reproduites. La table de friction par
classe est calculee sur DEV uniquement (meme run, avant le test),
puis appliquee sans modification. Novembre deja lu: secondaire."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_066'); O.mkdir(parents=True, exist_ok=True)
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
REF = {'grid': 3.0, 'min_add_s': 300, 'max_pos': 10, 'edges': (1.6, 1.4, 0.3), 'hard': 35.0, 'age_s': 86400}
LC = {**REF, 'edges': (2.4, 2.0, 0.8), 'hard': 50.0}
SCEN = [0, 0.005, 0.01, 0.02, 0.05]
def edge(n, cfg): return cfg['edges'][0] if n == 1 else (cfg['edges'][1] if n <= 3 else cfg['edges'][2])
def w_a3(classe, tercile): return min(2.5, (2.0 if classe == 'haute' else 1.0) * {'basse': 1.25, 'moyenne': 1.0, 'elevee': 0.5}[tercile])

def rejouer(G, arriv, politique, spread_med, modes):
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index; tsec = temps.astype('int64').to_numpy() // 10**9
    ouverts, fermes = [], []
    realise = 0.0; pic = 0.0; maxdd = 0.0; max_exp = 0.0; refus = 0; ajouts = 0; captures = 0; pnl_partiel = 0.0
    for i in range(len(G)):
        px_ask, px_bid = ask[i], bid[i]; spread_courant = px_ask - px_bid; restants = []
        for b in ouverts:
            s = b['s']; pxs = px_bid if s > 0 else px_ask; pm = float(np.mean(b['pos']))
            adv = -s * (pxs - pm); fav = s * (pxs - pm)
            b['mae'] = max(b['mae'], adv); b['mfe'] = max(b['mfe'], fav)
            flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01 * b['w']
            motif = None
            if adv >= b['cfg']['hard']: motif = 'HARD_STOP'
            elif tsec[i] - b['t0'] >= b['cfg']['age_s']: motif = 'AGE_MAX'
            elif fav >= edge(len(b['pos']), b['cfg']): motif = 'TARGET'
            if motif:
                realise += b['partiel'] + flottant
                fermes.append({'politique': politique, 'candidat': b['idx'], 'sortie': temps[i], 'side': 'buy' if s > 0 else 'sell',
                               'classe': b['classe'], 'mode': b['mode'], 'w': b['w'], 'n_positions': b['n_ouvertures'],
                               'ajouts_gagnants': b['ajg'], 'capture': int(b['captured']), 'pnl_partiel': b['partiel'],
                               'pnl_usd': b['partiel'] + flottant, 'mfe_unite': b['mfe'], 'mae_unite': b['mae'], 'motif': motif,
                               'duree_min': (tsec[i] - b['t0']) / 60})
            else:
                if politique == 'A7' and not b['captured'] and len(b['pos']) >= 2 and b['mfe'] >= 2 * edge(len(b['pos']), b['cfg']):
                    k = (len(b['pos']) + 1) // 2
                    part = sum(s * (pxs - p) for p in b['pos'][:k]) * 0.01 * b['w']
                    b['partiel'] += part; pnl_partiel += part; b['pos'] = b['pos'][k:]; b['captured'] = True; captures += 1
                if len(b['pos']) < b['cfg']['max_pos']:
                    px_in = px_ask if s > 0 else px_bid
                    ec = (b['pos'][-1] - px_in) if s > 0 else (px_in - b['pos'][-1])
                    if ec >= b['cfg']['grid'] and tsec[i] - b['dernier'] >= b['cfg']['min_add_s']:
                        b['pos'].append(float(px_in)); b['dernier'] = tsec[i]; b['n_ouvertures'] += 1
                ajout_ok = False
                if politique == 'A4': ajout_ok = True
                elif politique in ('A6', 'A7'): ajout_ok = b['mode'] == 'MODE1' and spread_courant <= spread_med
                if ajout_ok and b['ajg'] < 2 and fav >= 1.5 and tsec[i] - b['dernier'] >= 600:
                    b['pos'].append(float(px_ask if s > 0 else px_bid)); b['dernier'] = tsec[i]; b['ajg'] += 1; b['n_ouvertures'] += 1; ajouts += 1
                restants.append(b)
        ouverts = restants
        exposition = sum(len(b['pos']) * b['w'] for b in ouverts)
        for idx, c in arriv.get(i, []):
            classe, tercile = c.classe, c.tercile_vol
            if politique == 'P1':
                if classe == 'faible': refus += 1; continue
                cfg, w, mode = (LC if classe == 'haute' else REF), 1.0, 'P1'
            else:
                if classe == 'faible': refus += 1; continue
                cfg = LC if classe == 'haute' else REF
                w, mode = w_a3(classe, tercile), 'MODE1'
                if politique in ('A5', 'A6', 'A7'):
                    mode = modes.get(classe, 'MODE3')
                    if mode == 'MODE3': refus += 1; continue
                    if mode == 'MODE2': w *= 0.5
                if exposition >= 120 or (classe == 'moyenne' and exposition >= 80): refus += 1; continue
            s = 1 if c.side_candidate == 'buy' else -1
            ouverts.append({'s': s, 'cfg': cfg, 'w': w, 'mode': mode, 'pos': [float(px_ask if s > 0 else px_bid)], 'dernier': tsec[i],
                            't0': tsec[i], 'classe': classe, 'idx': idx, 'ajg': 0, 'n_ouvertures': 1, 'partiel': 0.0,
                            'captured': False, 'mfe': 0.0, 'mae': 0.0})
            exposition += w
        flottant_total = realise + sum(b['partiel'] + sum(b['s'] * ((px_bid if b['s'] > 0 else px_ask) - p) for p in b['pos']) * 0.01 * b['w'] for b in ouverts)
        pic = max(pic, flottant_total); maxdd = min(maxdd, flottant_total - pic); max_exp = max(max_exp, exposition)
    for b in ouverts:
        s = b['s']; pxs = bid[-1] if s > 0 else ask[-1]
        flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01 * b['w']; realise += b['partiel'] + flottant
        fermes.append({'politique': politique, 'candidat': b['idx'], 'sortie': temps[-1], 'side': 'buy' if s > 0 else 'sell', 'classe': b['classe'],
                       'mode': b['mode'], 'w': b['w'], 'n_positions': b['n_ouvertures'], 'ajouts_gagnants': b['ajg'], 'capture': int(b['captured']),
                       'pnl_partiel': b['partiel'], 'pnl_usd': b['partiel'] + flottant, 'mfe_unite': b['mfe'], 'mae_unite': b['mae'],
                       'motif': 'FIN_DONNEES', 'duree_min': (tsec[-1] - b['t0']) / 60})
    return pd.DataFrame(fermes), {'refus': refus, 'ajouts': ajouts, 'captures': captures, 'pnl_partiel': round(pnl_partiel, 2),
                                  'max_dd': round(maxdd, 2), 'max_exp': max_exp, 'pnl': round(realise, 2)}

def main():
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT).reset_index(drop=True)
    devmask = pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')
    dev, test = T[devmask].copy(), T[~devmask].copy().sort_values('ts_candidate').reset_index(drop=True)
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    q1, q2 = np.quantile(m.predict_proba((dev[FEAT] - mu) / sd)[:, 1], [1/3, 2/3])
    for D in (dev, test):
        sc = m.predict_proba((D[FEAT] - mu) / sd)[:, 1]
        D['classe'] = np.where(sc >= q2, 'haute', np.where(sc <= q1, 'faible', 'moyenne'))
    v1, v2 = dev.vol_15m.quantile([1/3, 2/3]).iloc[0], dev.vol_15m.quantile([1/3, 2/3]).iloc[1]
    for D in (dev, test): D['tercile_vol'] = np.where(D.vol_15m <= v1, 'basse', np.where(D.vol_15m <= v2, 'moyenne', 'elevee'))
    spread_med = float(dev.spread.median())
    Gfull = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    def arrivages(D, G):
        tsec = G.index.astype('int64').to_numpy() // 10**9; a = {}
        for idx, c in D.iterrows():
            i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
            if i + 10 < len(G): a.setdefault(i, []).append((idx, c))
        return a
    # --- table de friction DEV (A4) et modes ---
    Gd = Gfull[(Gfull.index >= dev.ts_candidate.min()) & (Gfull.index < pd.Timestamp('2026-11-01'))]
    Fd, _ = rejouer(Gd, arrivages(dev.reset_index(drop=True), Gd), 'A4', spread_med, {})
    lignes = []
    for cl in ['haute', 'moyenne']:
        s = Fd[Fd.classe == cl]; posp = float((s.n_positions * s.w).sum())
        lignes.append({'classe': cl, 'paniers_dev': len(s), 'pnl_dev': round(s.pnl_usd.sum(), 2), 'positions_ponderees_dev': round(posp, 1),
                       'friction_rupture_dev': round(s.pnl_usd.sum() / posp, 4) if posp else 0.0})
    TAB = pd.DataFrame(lignes); TAB.to_csv(O / 'dev_friction_table.csv', index=False); print(TAB.to_string(), flush=True)
    modes = {r.classe: ('MODE1' if r.friction_rupture_dev >= 0.01 else ('MODE2' if r.friction_rupture_dev >= 0.005 else 'MODE3')) for r in TAB.itertuples()}
    print('modes:', modes, flush=True)
    # --- evaluation novembre ---
    G = Gfull[Gfull.index >= pd.Timestamp('2026-11-01')]
    arr = arrivages(test, G)
    fermes_tous, resultats = [], {}
    for nom in ['P1', 'A4', 'A5', 'A6', 'A7']:
        F, meta = rejouer(G, arr, nom, spread_med, modes)
        fermes_tous.append(F); pnl = F.pnl_usd; gp, gn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
        posp = float((F.n_positions * F.w).sum())
        suite, pire_suite, courant = 0.0, 0.0, 0
        for v in pnl: courant, suite = (courant + 1, suite + v) if v < 0 else (0, 0.0); pire_suite = min(pire_suite, suite)
        top = pnl[pnl > 0].sort_values(ascending=False)
        r = {'candidats': len(test), 'paniers': len(F), 'pnl_brut_moteur': meta['pnl'], 'esperance_par_candidat': round(meta['pnl'] / len(test), 5),
             'pf': round(gp / gn, 3) if gn > 0 else None, 'max_dd_equity': meta['max_dd'], 'exposition_max': meta['max_exp'],
             'hard_stop_pct': round((F.motif == 'HARD_STOP').mean() * 100, 2), 'pire_panier': round(pnl.min(), 2), 'pire_suite': round(pire_suite, 2),
             'positions_ponderees': round(posp, 1), 'friction_rupture': round(meta['pnl'] / posp, 4) if posp else None,
             'ajouts_gagnants': meta['ajouts'], 'captures_partielles': meta['captures'], 'pnl_partiel_capture': meta['pnl_partiel'],
             'part_top10pct_gains': round(float(top.head(max(1, len(top) // 10)).sum() / gp), 3) if gp > 0 else 0.0,
             'buy_pnl': round(F[F.side == 'buy'].pnl_usd.sum(), 2), 'sell_pnl': round(F[F.side == 'sell'].pnl_usd.sum(), 2), 'refus': meta['refus']}
        for f in SCEN[1:]: r[f'pnl_net_f{f}'] = round(meta['pnl'] - f * posp, 2)
        for cap in [500, 1000, 5000]: r[f'dd_pct_capital_{cap}'] = round(-meta['max_dd'] / cap * 100, 1)
        resultats[nom] = r; print(nom, r, flush=True)
    pd.DataFrame(resultats).T.to_csv(O / 'cost_comparison.csv')
    F = pd.concat(fermes_tous); F.to_csv(O / 'cost_closed_baskets.csv', index=False)
    F['semaine'] = pd.to_datetime(F.sortie).dt.strftime('%Y-W%V')
    F.pivot_table(index='semaine', columns='politique', values='pnl_usd', aggfunc='sum').round(2).to_csv(O / 'cost_weekly.csv')
    C = test.copy(); C['friction_rupture_classe_dev'] = C.classe.map(dict(zip(TAB.classe, TAB.friction_rupture_dev)))
    C['mode_friction'] = C.classe.map(modes); C['mouvement_breakeven_unite_f001'] = 0.01 / 0.01
    C.to_csv(O / 'cost_per_candidate.csv', index=False)
if __name__ == '__main__': main()
