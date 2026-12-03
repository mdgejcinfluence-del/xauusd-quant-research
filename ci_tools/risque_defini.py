#!/usr/bin/env python3
"""RISQUE-DEFINI-V1 (spec 7ac3c067). Trade unique, stop ATR, objectif R.
Ticks CI 5 s bid/ask. Aucun futur: ATR/H4/excursion sur barres fermees."""
import glob, json, pathlib
import numpy as np, pandas as pd
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/RISQUE_DEFINI'); O.mkdir(parents=True, exist_ok=True)
morceaux = []
for f in sorted(glob.glob('/tmp/ma048ds/hfm_ticks_*.parquet')):
    d = pd.read_parquet(f)
    morceaux.append(d.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna())
G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
G.index = G.index.astype('datetime64[ns]'); G['mid'] = (G.bid + G.ask) / 2
M1 = G.mid.resample('1min').agg(['first', 'max', 'min', 'last']); M1.columns = ['open', 'high', 'low', 'close']
prix = M1.close.to_numpy(); midx = M1.index
h15 = M1.high.resample('15min').max(); l15 = M1.low.resample('15min').min(); c15 = M1.close.resample('15min').last()
tr = pd.concat([h15 - l15, (h15 - c15.shift()).abs(), (l15 - c15.shift()).abs()], axis=1).max(axis=1)
ATR = tr.ewm(alpha=1/14, adjust=False).mean()
atr_idx = ATR.index.astype('int64').to_numpy(); atr_v = ATR.to_numpy()
def atr_at(t):
    i = np.searchsorted(atr_idx, pd.Timestamp(t).value - 900 * 10**9, side='right') - 1  # derniere barre M15 fermee
    return float(atr_v[i]) if i >= 0 else np.nan
G5 = G.resample('5s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
bid_, ask_ = G5.bid.to_numpy(), G5.ask.to_numpy(); temps5 = G5.index; tsec5 = temps5.astype('int64').to_numpy() // 10**9
def trade(i0, s, stop_d, R, age_s=86400):
    entree = float(ask_[i0] if s > 0 else bid_[i0])
    stop = entree - s * stop_d; obj = entree + s * R * stop_d
    dd = 0.0; i = i0; motif = 'AGE'
    fin = min(len(bid_) - 1, i0 + age_s // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]
        dd = min(dd, s * (pxs - entree))
        if s > 0:
            if pxs <= stop: motif = 'STOP'; break
            if pxs >= obj: motif = 'OBJECTIF'; break
        else:
            if pxs >= stop: motif = 'STOP'; break
            if pxs <= obj: motif = 'OBJECTIF'; break
        if tsec5[i] - tsec5[i0] >= age_s: break
    pxs = bid_[i] if s > 0 else ask_[i]
    return {'fin': temps5[i], 'entree': entree, 'stop_dist': float(stop_d), 'pnl_usd_lot001': float(s * (pxs - entree)),
            'pire_flottant_lot001': float(dd), 'motif': motif}
def signaux(d0, d1, X=4.0):
    ev = []
    for i in np.where((midx >= d0) & (midx < d1))[0]:
        if i < 250: continue
        t = midx[i]
        if not (4 <= t.hour < 20): continue
        r240 = prix[i - 1] - prix[i - 241]; s = 1 if r240 > 0 else -1
        if -s * (prix[i - 1] - prix[i - 31]) >= X: ev.append((t, s))
    return ev
def run(d0, d1, k, R):
    out = []; libre = pd.Timestamp(d0)
    for t, s in signaux(d0, d1):
        if t < libre: continue
        a = atr_at(t)
        if not np.isfinite(a): continue
        i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
        if i0 + 10 >= len(bid_): continue
        r = trade(i0, s, k * a, R); libre = pd.Timestamp(r['fin'])
        out.append({'seed': t, 'side': 'buy' if s > 0 else 'sell', 'atr': a, **r})
    return pd.DataFrame(out)
def bilan(D, cap=5000.0):
    if not len(D): return {'n_trades': 0}
    eq = np.concatenate([[0.0], np.cumsum(D.pnl_usd_lot001.to_numpy())])
    dd = float((eq - np.maximum.accumulate(eq)).min())
    return {'n_trades': len(D), 'profit_usd_lot001': round(float(D.pnl_usd_lot001.sum()), 2),
            'taux_reussite_pct': round(float((D.pnl_usd_lot001 > 0).mean() * 100), 1),
            'pire_perte_lot001': round(float(D.pnl_usd_lot001.min()), 2),
            'pire_flottant_lot001': round(float(D.pire_flottant_lot001.min()), 2),
            'drawdown_equity_lot001': round(dd, 2), 'drawdown_pct_capital_5000_lot010': round(dd * 10 / cap * 100, 2),
            'motifs': D.motif.value_counts().to_dict()}
grille = {}
for k in (1, 1.5, 2):
    for R in (1, 2, 3):
        D = run('2026-10-01', '2026-11-01', k, R)
        grille[f'k{k}_R{R}'] = bilan(D); print('OCT', k, R, grille[f'k{k}_R{R}'], flush=True)
choix = max(grille, key=lambda kk: grille[kk]['profit_usd_lot001'])
k_c, R_c = (float(x) for x in choix[1:].split('_R'))
DO = run('2026-10-01', '2026-11-01', k_c, R_c); DO.to_csv(O / 'trades_octobre_choisis.csv', index=False)
DN = run('2026-11-01', '2026-12-01', k_c, R_c); DN.to_csv(O / 'trades_novembre_figes.csv', index=False)
p1 = {'grille_octobre': grille, 'choix_fige': choix, 'octobre': bilan(DO), 'novembre_fige': bilan(DN)}
(O / 'point1_risque_defini.json').write_text(json.dumps(p1, indent=1, default=str)); print('P1', p1, flush=True)
# ---------- 1000 tirages conditionnes avec stop/objectif choisis ----------
rng = np.random.default_rng(42)
# pool: minutes eligibles oct+nov (cote H4, excursion >= 4) — reconstruction minute
pool = []
for i in range(250, len(midx)):
    t = midx[i]
    if not ('2026-10-01' <= str(t.date()) < '2026-12-01') or not (4 <= t.hour < 20): continue
    r240 = prix[i - 1] - prix[i - 241]; s = 1 if r240 > 0 else -1
    if -s * (prix[i - 1] - prix[i - 31]) >= 4: pool.append((t, s))
pool = pd.DataFrame(pool, columns=['t', 's'])
tir = pool.iloc[rng.choice(len(pool), size=min(1000, len(pool)), replace=False)]
res_t = []
for r in tir.itertuples():
    a = atr_at(r.t)
    if not np.isfinite(a): continue
    i0 = int(np.searchsorted(tsec5, pd.Timestamp(r.t).timestamp()))
    if i0 + 10 < len(bid_): res_t.append(trade(i0, int(r.s), k_c * a, R_c)['pnl_usd_lot001'])
res_s = list(DO.pnl_usd_lot001) + list(DN.pnl_usd_lot001)
rt, rs = np.array(res_t), np.array(res_s)
p_tir = {'n_tirages': len(rt), 'tirages_median': round(float(np.median(rt)), 2), 'tirages_moyen': round(float(rt.mean()), 2),
         'tirages_pct_gagnants': round(float((rt > 0).mean() * 100), 1),
         'algo_median': round(float(np.median(rs)), 2), 'algo_moyen': round(float(rs.mean()), 2),
         'algo_pct_gagnants': round(float((rs > 0).mean() * 100), 1),
         'rang_median_algo_pct': round(float((rt < np.median(rs)).mean() * 100), 1)}
(O / 'point1_tirages.json').write_text(json.dumps(p_tir, indent=1)); print('TIRAGES', p_tir, flush=True)
# ---------- comparaison grid + ruine bootstrap ----------
D2 = pd.concat([DO, DN], ignore_index=True)
comp = {}
for nom, f in (('lot001', 1.0), ('lot010', 10.0)):
    rng2 = np.random.default_rng(7)
    pnls = (D2.pnl_usd_lot001 * f).to_numpy(); flots = (D2.pire_flottant_lot001 * f).to_numpy()
    ruines = 0
    for _ in range(1000):
        idx = rng2.integers(0, len(D2), size=len(D2)); eq = 5000.0; ruine = False
        for j in idx:
            if eq + flots[j] <= 0: ruine = True; break
            eq += pnls[j]
            if eq <= 0: ruine = True; break
        ruines += ruine
    comp[nom] = {'profit_octnov_usd': round(float(pnls.sum()), 2), 'pire_perte_usd': round(float(pnls.min()), 2),
                 'pire_flottant_usd': round(float(flots.min()), 2), 'probabilite_ruine_bootstrap': round(ruines / 1000, 3)}
p2 = {'risque_defini_octnov': {**bilan(D2), 'comparaison_capital_5000': comp}}
(O / 'point2_comparaison.json').write_text(json.dumps(p2, indent=1, default=str)); print('P2', p2, flush=True)
print('RISQUE DEFINI TERMINE', flush=True)
