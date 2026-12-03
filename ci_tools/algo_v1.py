#!/usr/bin/env python3
"""ALGO-V1-PROPRE points 1-3 (spec 79d4b584). Ticks CI, moteur 5 s
bid/ask, aucun futur (barres fermees pour H4/excursion)."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/ALGO_V1'); O.mkdir(parents=True, exist_ok=True)
morceaux = []
for f in sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet')):
    d = pd.read_parquet(f)
    morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
G.index = G.index.astype('datetime64[ns]'); G['mid'] = (G.bid + G.ask) / 2
M1 = G.mid.resample('1min').last().dropna()
prix = M1.to_numpy(); midx = M1.index
G5 = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
bid_, ask_ = G5.bid.to_numpy(), G5.ask.to_numpy(); temps5 = G5.index; tsec5 = temps5.astype('int64').to_numpy() // 10**9
def rejouer(i0, s, max_pos=10, hard_usd=None, grid=3.28, min_add_s=354, edges=(1.52, 1.43, 0.86), age_s=86400):
    pos = [float(ask_[i0] if s > 0 else bid_[i0])]; dernier = tsec5[i0]; dd = 0.0; i = i0; motif = 'FIN'
    fin = min(len(bid_) - 1, i0 + age_s // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]; pm = float(np.mean(pos))
        fl = sum(s * (pxs - p) for p in pos); dd = min(dd, fl)
        if hard_usd is not None and fl <= -hard_usd: motif = 'COUPE'; break
        if tsec5[i] - tsec5[i0] >= age_s: motif = 'AGE'; break
        e = edges[0] if len(pos) == 1 else (edges[1] if len(pos) <= 3 else edges[2])
        if s * (pxs - pm) >= e: motif = 'CIBLE'; break
        if len(pos) < max_pos:
            px_in = ask_[i] if s > 0 else bid_[i]; ec = (pos[-1] - px_in) if s > 0 else (px_in - pos[-1])
            if ec >= grid and tsec5[i] - dernier >= min_add_s: pos.append(float(px_in)); dernier = tsec5[i]
    pxs = bid_[i] if s > 0 else ask_[i]
    pnl_u = float(sum(s * (pxs - p) for p in pos) / len(pos))
    return {'fin': temps5[i], 'n_pos': len(pos), 'pnl_par_unite': pnl_u,
            'pnl_usd_lot001': pnl_u * len(pos), 'pire_flottant_lot001': float(dd), 'motif': motif}
def entrees(d0, d1, X):
    ev = []
    idx = np.where((midx >= d0) & (midx < d1))[0]
    for i in idx:
        if i < 250: continue
        t = midx[i]
        if not (4 <= t.hour < 20): continue
        r240 = prix[i - 1] - prix[i - 241]; s = 1 if r240 > 0 else -1  # barres fermees avant t
        if -s * (prix[i - 1] - prix[i - 31]) >= X: ev.append((t, s))
    return ev
def run(d0, d1, X, **kw):
    out = []; libre = pd.Timestamp(d0)
    for t, s in entrees(d0, d1, X):
        if t < libre: continue
        i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
        if i0 + 10 >= len(bid_): continue
        r = rejouer(i0, s, **kw); libre = pd.Timestamp(r['fin'])
        out.append({'seed': t, 'side': 'buy' if s > 0 else 'sell', **r})
    return pd.DataFrame(out)
def bilan(D):
    if not len(D): return {'n_paniers': 0}
    return {'n_paniers': len(D), 'profit_par_unite': round(float(D.pnl_par_unite.sum()), 2),
            'profit_usd_lot001': round(float(D.pnl_usd_lot001.sum()), 2),
            'pire_flottant_lot001': round(float(D.pire_flottant_lot001.min()), 2),
            'pct_paniers_perdants': round(float((D.pnl_usd_lot001 < 0).mean() * 100), 1),
            'pire_panier_lot001': round(float(D.pnl_usd_lot001.min()), 2),
            'motifs': D.motif.value_counts().to_dict()}
# ---------- POINT 1: choix de X sur octobre, novembre fige ----------
grille = {}
for X in (3, 4, 5, 6):
    D = run('2026-10-01', '2026-11-01', X); D.to_csv(O / f'point1_octobre_X{X}.csv', index=False)
    grille[X] = bilan(D); print('OCT X', X, grille[X], flush=True)
X_choisi = max(grille, key=lambda k: grille[k]['profit_usd_lot001'])
DN = run('2026-11-01', '2026-12-01', X_choisi); DN.to_csv(O / 'point1_novembre_fige.csv', index=False)
DO = run('2026-10-01', '2026-11-01', X_choisi)
p1 = {'grille_octobre': {str(k): v for k, v in grille.items()}, 'X_choisi_octobre': X_choisi,
      'octobre_recap': bilan(DO), 'novembre_fige': bilan(DN)}
(O / 'point1_algo_v1.json').write_text(json.dumps(p1, indent=1, default=str)); print('P1', p1, flush=True)
# ---------- POINT 2: protections oct+nov, capital 5000, lot base 0,10 ----------
CAP = 5000.0; LOT_BASE = 10.0  # x unite 0,01
plein50 = sum(-(50 - 3.28 * k) for k in range(10))  # panier plein a -50 USD, par unite
lot_c = int(0.30 * CAP / abs(plein50) * 100) / 100 * 0.01  # plus grand lot (pas de 0,01) sous 30%
facteur_c = (lot_c / 0.01)
variantes = {
 'a_plafond6_seul': dict(max_pos=6),
 'b_coupe_moins10pct_capital': dict(max_pos=10, hard_usd=0.10 * CAP / LOT_BASE),  # flottant par unite: coupe a -500 USD au lot 0,10 = -50/unite
 'c_lot_reduit': dict(max_pos=10)}
paniers_var = {}
res2 = {'capital_scenario': CAP, 'lot_base_comparaison': 0.10, 'lot_reduit_calcule': round(float(lot_c), 2),
        'plein_panier_moins50_par_unite': round(float(plein50), 1)}
for nom, kw in variantes.items():
    D = pd.concat([run('2026-10-01', '2026-11-01', X_choisi, **kw), run('2026-11-01', '2026-12-01', X_choisi, **kw)], ignore_index=True)
    D.to_csv(O / f'point2_{nom}.csv', index=False); paniers_var[nom] = D
    f = facteur_c if nom == 'c_lot_reduit' else LOT_BASE
    res2[nom] = {'n_paniers': len(D), 'profit_net_usd': round(float(D.pnl_usd_lot001.sum() * f), 2),
                 'pire_flottant_usd': round(float(D.pire_flottant_lot001.min() * f), 2),
                 'pire_flottant_pct_capital': round(float(D.pire_flottant_lot001.min() * f / CAP * 100), 1),
                 'pct_paniers_perdants': round(float((D.pnl_usd_lot001 < 0).mean() * 100), 1)}
    # ruine bootstrap: chemins de paniers tires avec remise, equity + flottant intra puis PnL
    rng = np.random.default_rng(7)
    pnls = (D.pnl_usd_lot001 * f).to_numpy(); flots = (D.pire_flottant_lot001 * f).to_numpy()
    ruines = 0; n_chemins = 1000; longueur = len(D)
    for _ in range(n_chemins):
        idx = rng.integers(0, longueur, size=longueur); eq = CAP; ruine = False
        for j in idx:
            if eq + flots[j] <= 0: ruine = True; break
            eq += pnls[j]
            if eq <= 0: ruine = True; break
        ruines += ruine
    res2[nom]['probabilite_ruine_bootstrap'] = round(ruines / n_chemins, 3)
(O / 'point2_protections.json').write_text(json.dumps(res2, indent=1, default=str)); print('P2', res2, flush=True)
# ---------- POINT 3: pire cas ----------
# fenetres 6 h de plus fort mouvement directionnel (M1, 24/09-30/11)
mv6 = M1 - M1.shift(360); top = mv6.abs().nlargest(3)
fenetres = []
for t, v in top.items():
    d0 = t - pd.Timedelta(hours=6)
    D = run(str(d0), str(t), X_choisi)
    fenetres.append({'fin_fenetre': str(t), 'mouvement_6h_usd': round(float(v), 1), 'n_paniers_algo': len(D),
                     'pire_flottant_lot001': round(float(D.pire_flottant_lot001.min()), 2) if len(D) else None,
                     'profit_lot001': round(float(D.pnl_usd_lot001.sum()), 2) if len(D) else 0.0})
fl100 = sum(-(100 - 3.28 * k) for k in range(10))
survie = {f'lot_{l}': {'perte_flottante_usd': round(abs(fl100) * (l / 0.01), 0),
                       'capital_minimum_survie_hors_marge_usd': round(abs(fl100) * (l / 0.01), 0)} for l in (0.01, 0.04, 0.10, 0.19)}
p3 = {'fenetres_plus_forte_tendance_6h': fenetres,
      'mouvement_adverse_100usd_sans_retour': {'perte_par_unite_001': round(float(fl100), 1), 'par_lot': survie},
      'lecture': 'survie = perte flottante <= capital, hors marge/stop-out broker non documentes'}
(O / 'point3_pire_cas.json').write_text(json.dumps(p3, indent=1, default=str)); print('P3', p3, flush=True)
print('ALGO V1 TERMINE', flush=True)
