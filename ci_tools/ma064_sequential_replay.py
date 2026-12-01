#!/usr/bin/env python3
"""MA-064: replay SEQUENTIEL portefeuille complet (experience
principale preenregistree). Grille 5 s bid/ask, candidats MA-059
de novembre 2026 (DEJA LU: etiquete non vierge, attribution et
verification d'implementation, PAS une validation prospective).
Chaque politique: memes candidats dans l'ordre, etat propre,
paniers simultanes autorises et mesures, aucun capital fictif
(contraintes non documentees MA-061). Parametres = spec figee
MA-064 (repris a l'identique de MA-063)."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from sklearn.linear_model import LogisticRegression
O = pathlib.Path('docs/checkpoints/MA_064'); O.mkdir(parents=True, exist_ok=True)
FEAT = ['ret_5s', 'ret_15s', 'ret_30s', 'ret_60s', 'bounce_orientee', 'dist_ema_oriente', 'range_15m', 'range_5m', 'vol_15m', 'spread', 'hour', 'signe']
REF = {'grid': 3.0, 'min_add_s': 300, 'max_pos': 10, 'edges': (1.6, 1.4, 0.3), 'hard': 35.0, 'age_s': 86400}
LC = {**REF, 'edges': (2.4, 2.0, 0.8), 'hard': 50.0}
REF50 = {**REF, 'hard': 50.0}
def edge(n, cfg): return cfg['edges'][0] if n == 1 else (cfg['edges'][1] if n <= 3 else cfg['edges'][2])
def cfg_politique(nom, classe):
    if nom == 'P0': return REF
    if nom == 'P2': return REF50
    if nom == 'P1': return None if classe == 'faible' else (LC if classe == 'haute' else REF)
    if nom == 'P3': return None if classe == 'faible' else (LC if classe == 'haute' else REF50)

def main():
    T = pd.read_csv('docs/checkpoints/MA_059/entry_detection_training_set.csv', parse_dates=['ts_candidate'])
    T = T[~T.ambigu].dropna(subset=FEAT).reset_index(drop=True)
    dev = T[pd.to_datetime(T.ts_candidate) < pd.Timestamp('2026-11-01')]
    test = T[pd.to_datetime(T.ts_candidate) >= pd.Timestamp('2026-11-01')].copy().sort_values('ts_candidate').reset_index(drop=True)
    y = (dev.engine_label == 'engine_positive').astype(int)
    mu, sd = dev[FEAT].mean(), dev[FEAT].std().replace(0, 1)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit((dev[FEAT] - mu) / sd, y)
    score_dev = m.predict_proba((dev[FEAT] - mu) / sd)[:, 1]
    q1, q2 = np.quantile(score_dev, [1/3, 2/3])
    test['score'] = m.predict_proba((test[FEAT] - mu) / sd)[:, 1]
    test['classe'] = np.where(test.score >= q2, 'haute', np.where(test.score <= q1, 'faible', 'moyenne'))
    test.to_csv(O / 'sequential_candidates_scored.csv', index=False)
    G = pd.read_parquet('/tmp/ma050/grid1s.parquet').resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
    G = G[G.index >= pd.Timestamp('2026-11-01')]
    bid, ask = G.bid.to_numpy(), G.ask.to_numpy(); temps = G.index
    tsec = temps.astype('int64').to_numpy() // 10**9
    arriv = {}
    for _, c in test.iterrows():
        i = int(np.searchsorted(tsec, pd.Timestamp(c.ts_candidate).timestamp()))
        if i + 10 < len(G): arriv.setdefault(i, []).append(c)
    resultats, fermes_tous = {}, []
    for nom in ['P0', 'P1', 'P2', 'P3']:
        ouverts, fermes = [], []
        realise = 0.0; pic = 0.0; maxdd = 0.0; max_paniers = 0; max_positions = 0; refus = 0
        for i in range(len(G)):
            px_ask, px_bid = ask[i], bid[i]
            restants = []
            for b in ouverts:
                s = b['s']; pxs = px_bid if s > 0 else px_ask; pm = float(np.mean(b['pos']))
                adv = -s * (pxs - pm)
                b['exc_max'] = max(b['exc_max'], adv)
                flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01
                b['dd_min'] = min(b['dd_min'], flottant)
                motif = None
                if adv >= b['cfg']['hard']: motif = 'HARD_STOP'
                elif tsec[i] - b['t0'] >= b['cfg']['age_s']: motif = 'AGE_MAX'
                elif s * (pxs - pm) >= edge(len(b['pos']), b['cfg']): motif = 'TARGET'
                if motif:
                    realise += flottant
                    fermes.append({'politique': nom, 'entree': b['debut'], 'sortie': temps[i], 'side': 'buy' if s > 0 else 'sell',
                                   'classe': b['classe'], 'n_positions': len(b['pos']), 'pnl_usd': flottant,
                                   'dd_flottant_min': b['dd_min'], 'excursion_adverse_max': b['exc_max'], 'motif': motif,
                                   'duree_min': (tsec[i] - b['t0']) / 60})
                else:
                    if len(b['pos']) < b['cfg']['max_pos']:
                        px_in = px_ask if s > 0 else px_bid
                        ec = (b['pos'][-1] - px_in) if s > 0 else (px_in - b['pos'][-1])
                        if ec >= b['cfg']['grid'] and tsec[i] - b['dernier'] >= b['cfg']['min_add_s']:
                            b['pos'].append(float(px_in)); b['dernier'] = tsec[i]
                    restants.append(b)
            ouverts = restants
            for c in arriv.get(i, []):
                cfg = cfg_politique(nom, c.classe)
                if cfg is None: refus += 1; continue
                s = 1 if c.side_candidate == 'buy' else -1
                ouverts.append({'s': s, 'cfg': cfg, 'pos': [float(px_ask if s > 0 else px_bid)], 'dernier': tsec[i],
                                't0': tsec[i], 'debut': temps[i], 'classe': c.classe, 'dd_min': 0.0, 'exc_max': 0.0})
            flottant_total = realise + sum(sum(b['s'] * ((px_bid if b['s'] > 0 else px_ask) - p) for p in b['pos']) * 0.01 for b in ouverts)
            pic = max(pic, flottant_total); maxdd = min(maxdd, flottant_total - pic)
            max_paniers = max(max_paniers, len(ouverts)); max_positions = max(max_positions, sum(len(b['pos']) for b in ouverts))
        for b in ouverts:  # cloture forcee fin de donnees
            s = b['s']; pxs = bid[-1] if s > 0 else ask[-1]
            flottant = sum(s * (pxs - p) for p in b['pos']) * 0.01; realise += flottant
            fermes.append({'politique': nom, 'entree': b['debut'], 'sortie': temps[-1], 'side': 'buy' if s > 0 else 'sell',
                           'classe': b['classe'], 'n_positions': len(b['pos']), 'pnl_usd': flottant, 'dd_flottant_min': b['dd_min'],
                           'excursion_adverse_max': b['exc_max'], 'motif': 'FIN_DONNEES', 'duree_min': (tsec[-1] - b['t0']) / 60})
        F = pd.DataFrame(fermes); fermes_tous.append(F)
        pnl = F.pnl_usd; gp, gn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
        suite, pire_suite, courant = 0.0, 0.0, 0
        for v in pnl: courant, suite = (courant + 1, suite + v) if v < 0 else (0, 0.0); pire_suite = min(pire_suite, suite)
        npos = int(F.n_positions.sum())
        resultats[nom] = {'candidats': len(test), 'refus': refus, 'paniers': len(F), 'pnl_total': round(realise, 3),
            'esperance_par_candidat': round(realise / len(test), 5), 'pf_panier': round(gp / gn, 3) if gn > 0 else None,
            'max_dd_equity': round(maxdd, 2), 'max_paniers_simultanes': max_paniers, 'max_positions_simultanees': max_positions,
            'hard_stop_pct': round((F.motif == 'HARD_STOP').mean() * 100, 2), 'pire_panier': round(pnl.min(), 2),
            'pire_suite_pertes': round(pire_suite, 2), 'duree_mediane_min': round(F.duree_min.median(), 1),
            'positions_total': npos, 'pnl_slippage_005': round(realise - 0.05 * npos, 2), 'pnl_slippage_010': round(realise - 0.10 * npos, 2),
            'paniers_excursion_sup35': int((F.excursion_adverse_max > 35).sum()), 'paniers_excursion_sup50': int((F.excursion_adverse_max > 50).sum())}
        print(nom, resultats[nom], flush=True)
    pd.DataFrame(resultats).T.to_csv(O / 'sequential_portfolio_results.csv')
    pd.concat(fermes_tous).to_csv(O / 'sequential_closed_baskets.csv', index=False)
    F = pd.concat(fermes_tous); F['semaine'] = pd.to_datetime(F.sortie).dt.strftime('%Y-W%V')
    F.pivot_table(index='semaine', columns='politique', values='pnl_usd', aggfunc='sum').round(2).to_csv(O / 'sequential_weekly_stability.csv')
if __name__ == '__main__': main()
