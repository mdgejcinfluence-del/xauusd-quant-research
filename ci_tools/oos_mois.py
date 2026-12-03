#!/usr/bin/env python3
"""HORS-ECHANTILLON par mois (spec c6efa00a): collecte Dukascopy du
mois (regeneration MA-068), prix R1 (mid +/- spread HFM horaire
median), rejeu regles FIGEES grid + risque defini, regimes,
tirages conditionnes (125/mois x 8 = 1 000). Idempotent: SKIP si
les sorties du mois existent."""
import concurrent.futures, json, pathlib, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure
O = pathlib.Path('docs/checkpoints/STRATEGIE_TRADER003/HORS_ECHANTILLON'); O.mkdir(parents=True, exist_ok=True)
MOIS = sys.argv[1]
if (O / f'resultats_{MOIS}.json').exists():
    print(MOIS, 'SKIP (deja fait)'); sys.exit(0)
def dl(h):
    for _ in range(2):
        try:
            d = telecharger_heure(h)
            if d is not None: return d
        except Exception: pass
        time.sleep(1)
    return None
morceaux, inv = [], []
for jour in pd.date_range(f'{MOIS}-01', periods=31, freq='D'):
    if jour.strftime('%Y-%m') != MOIS: continue
    heures = [jour + pd.Timedelta(hours=hh) for hh in range(24)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: res = list(ex.map(dl, heures))
    m = [d for d in res if d is not None and len(d)]
    if m: morceaux.append(pd.concat(m))
    inv.append({'jour': str(jour.date()), 'ticks': int(sum(len(x) for x in m)), 'heures_ok': len(m)})
D = pd.concat(morceaux).sort_values('ts')
G = D.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
G = G[~G.index.duplicated(keep='last')]; G.index = G.index.astype('datetime64[ns]')
man = json.load(open('docs/checkpoints/MA_068/2026_DATASET_MANIFEST.json'))['mois'][MOIS]
print(MOIS, 'grille 1s:', len(G), 'manifest:', man['grille_secondes'], 'ecart:', len(G) - man['grille_secondes'], flush=True)
G['mid'] = (G.bid + G.ask) / 2
modele = json.load(open('docs/checkpoints/MA_068/hfm_spread_model.json'))['par_heure']
spread_h = G.index.hour.map(lambda h: modele[str(int(h))][0])
G['bid_r'] = G.mid - spread_h / 2; G['ask_r'] = G.mid + spread_h / 2
M1 = G.mid.resample('1min').agg(['first', 'max', 'min', 'last']); M1.columns = ['open', 'high', 'low', 'close']
prix = M1.close.to_numpy(); midx = M1.index
h15 = M1.high.resample('15min').max(); l15 = M1.low.resample('15min').min(); c15 = M1.close.resample('15min').last()
tr = pd.concat([h15 - l15, (h15 - c15.shift()).abs(), (l15 - c15.shift()).abs()], axis=1).max(axis=1)
ATR = tr.ewm(alpha=1/14, adjust=False).mean()
atr_idx = ATR.index.astype('int64').to_numpy(); atr_v = ATR.to_numpy()
def atr_at(t):
    i = np.searchsorted(atr_idx, pd.Timestamp(t).value - 900 * 10**9, side='right') - 1
    return float(atr_v[i]) if i >= 0 else np.nan
G5 = G.resample('5s').agg({'bid_r': 'last', 'ask_r': 'last'}).ffill().dropna()
bid_, ask_ = G5.bid_r.to_numpy(), G5.ask_r.to_numpy(); temps5 = G5.index; tsec5 = temps5.astype('int64').to_numpy() // 10**9
def rejouer_grid(i0, s):
    pos = [float(ask_[i0] if s > 0 else bid_[i0])]; dernier = tsec5[i0]; dd = 0.0; i = i0; motif = 'FIN_MOIS'
    fin = min(len(bid_) - 1, i0 + 86400 // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]; pm = float(np.mean(pos))
        dd = min(dd, sum(s * (pxs - p) for p in pos))
        if tsec5[i] - tsec5[i0] >= 86400: motif = 'AGE'; break
        e = 1.52 if len(pos) == 1 else (1.43 if len(pos) <= 3 else 0.86)
        if s * (pxs - pm) >= e: motif = 'CIBLE'; break
        if len(pos) < 10:
            px_in = ask_[i] if s > 0 else bid_[i]; ec = (pos[-1] - px_in) if s > 0 else (px_in - pos[-1])
            if ec >= 3.28 and tsec5[i] - dernier >= 354: pos.append(float(px_in)); dernier = tsec5[i]
    pxs = bid_[i] if s > 0 else ask_[i]; pnl_u = float(sum(s * (pxs - p) for p in pos) / len(pos))
    return {'fin': temps5[i], 'n_pos': len(pos), 'pnl_par_unite': pnl_u, 'pnl_usd_lot001': pnl_u * len(pos),
            'pire_flottant_lot001': float(dd), 'motif': motif, 'duree_min': (tsec5[i] - tsec5[i0]) / 60}
def trade_rd(i0, s, stop_d):
    entree = float(ask_[i0] if s > 0 else bid_[i0]); stop = entree - s * stop_d; obj = entree + s * stop_d
    dd = 0.0; i = i0; motif = 'FIN_MOIS'
    fin = min(len(bid_) - 1, i0 + 86400 // 5 + 2)
    for i in range(i0 + 1, fin + 1):
        pxs = bid_[i] if s > 0 else ask_[i]; dd = min(dd, s * (pxs - entree))
        if (s > 0 and pxs <= stop) or (s < 0 and pxs >= stop): motif = 'STOP'; break
        if (s > 0 and pxs >= obj) or (s < 0 and pxs <= obj): motif = 'OBJECTIF'; break
        if tsec5[i] - tsec5[i0] >= 86400: motif = 'AGE'; break
    pxs = bid_[i] if s > 0 else ask_[i]
    return {'fin': temps5[i], 'pnl_usd_lot001': float(s * (pxs - entree)), 'pire_flottant_lot001': float(dd), 'motif': motif}
def regime(i):
    if i < 7200: return 'inconnu'
    r = (prix[i - 1] - prix[i - 7201]) / prix[i - 7201] * 100
    return 'haussier' if r > 0.5 else ('baissier' if r < -0.5 else 'range')
entrees_l = []
for i in range(250, len(midx)):
    t = midx[i]
    if str(t)[:7] != MOIS: continue
    if not (1 <= t.hour < 16): continue  # 04-19 serveur = 01-16 UTC (UTC+3 declare)
    r240 = prix[i - 1] - prix[i - 241]; s = 1 if r240 > 0 else -1
    if -s * (prix[i - 1] - prix[i - 31]) >= 4: entrees_l.append((i, t, s))
print(MOIS, 'signaux:', len(entrees_l), flush=True)
def run_grid():
    out = []; libre_i = -1
    for i, t, s in entrees_l:
        i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
        if i0 <= libre_i or i0 + 10 >= len(bid_): continue
        r = rejouer_grid(i0, s); libre_i = int(np.searchsorted(tsec5, pd.Timestamp(r['fin']).timestamp()))
        out.append({'seed': t, 'side': 'buy' if s > 0 else 'sell', 'regime': regime(i), **r})
    return pd.DataFrame(out)
def run_rd():
    out = []; libre_i = -1
    for i, t, s in entrees_l:
        a = atr_at(t)
        if not np.isfinite(a): continue
        i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
        if i0 <= libre_i or i0 + 10 >= len(bid_): continue
        r = trade_rd(i0, s, 2 * a); libre_i = int(np.searchsorted(tsec5, pd.Timestamp(r['fin']).timestamp()))
        out.append({'seed': t, 'side': 'buy' if s > 0 else 'sell', 'regime': regime(i), **r})
    return pd.DataFrame(out)
DG = run_grid(); DG.to_csv(O / f'grid_{MOIS}.csv', index=False)
DR = run_rd(); DR.to_csv(O / f'risque_defini_{MOIS}.csv', index=False)
# tirages conditionnes: 125 par mois, graine 42 + numero de mois
rng = np.random.default_rng(42 + int(MOIS[-2:]))
pool = [(i, t, s) for i, t, s in entrees_l]
choix = rng.choice(len(pool), size=min(125, len(pool)), replace=False) if pool else []
rt_g, rt_r = [], []
for j in choix:
    i, t, s = pool[int(j)]; i0 = int(np.searchsorted(tsec5, pd.Timestamp(t).timestamp()))
    if i0 + 10 >= len(bid_): continue
    rt_g.append(rejouer_grid(i0, s)['pnl_par_unite'])
    a = atr_at(t)
    if np.isfinite(a): rt_r.append(trade_rd(i0, s, 2 * a)['pnl_usd_lot001'])
res = {'mois': MOIS, 'grille_secondes': len(G), 'manifest_secondes': man['grille_secondes'],
       'jours_avec_donnees': int(sum(1 for x in inv if x['ticks'] > 0)), 'ticks_total': int(sum(x['ticks'] for x in inv)),
       'n_signaux': len(entrees_l),
       'grid': {'n': len(DG), 'profit_lot001': round(float(DG.pnl_usd_lot001.sum()), 2) if len(DG) else 0.0},
       'risque_defini': {'n': len(DR), 'profit_lot001': round(float(DR.pnl_usd_lot001.sum()), 2) if len(DR) else 0.0},
       'tirages_grid_par_unite': [round(float(x), 3) for x in rt_g], 'tirages_rd_lot001': [round(float(x), 3) for x in rt_r]}
(O / f'resultats_{MOIS}.json').write_text(json.dumps(res, indent=1, default=str))
print(MOIS, 'TERMINE grid', res['grid'], 'rd', res['risque_defini'], flush=True)
