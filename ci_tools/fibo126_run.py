#!/usr/bin/env python3
"""FIBO-126: execution unique selon SPEC_FIBO_126.json (sha bb8dac46)."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from scipy import stats
from prop_moteur import O

fichiers = sorted(glob.glob(str(O / 'bars/BARS_XAUUSD_*.csv.gz')))
frames = []
for f in fichiers:
    d = pd.read_csv(f, parse_dates=['ts'], usecols=['ts', 'bid_o', 'bid_h', 'bid_l', 'bid_c', 'ask_o', 'ask_h', 'ask_l', 'ask_c'])
    d['mois'] = f.split('_')[-1].replace('.csv.gz', '')
    frames.append(d)
M = pd.concat(frames).drop_duplicates('ts').sort_values('ts')
for c in ['o', 'h', 'l', 'c']:
    M[c] = (M[f'bid_{c}'] + M[f'ask_{c}']) / 2
M['m45'] = M.ts.dt.floor('45min')
G = M.groupby(['mois', 'm45']).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'),
                                   bid_h=('bid_h', 'max'), bid_l=('bid_l', 'min'), ask_c=('ask_c', 'last'),
                                   ts=('ts', 'first')).reset_index()

trades = []
for mois, g in G.groupby('mois'):
    g = g.reset_index(drop=True)
    H, L, C = g.h.values, g.l.values, g.c.values
    n = len(g)
    piv_haut = np.zeros(n, bool); piv_bas = np.zeros(n, bool)
    for i in range(5, n - 5):
        if H[i] == H[i-5:i+6].max(): piv_haut[i] = True
        if L[i] == L[i-5:i+6].min(): piv_bas[i] = True
    jambe = None; en_position = None
    for i in range(n):
        # confirmation des pivots a i-5 (fractal 5)
        j = i - 5
        if j >= 5:
            if piv_bas[j] and (jambe is None or L[j] != jambe.get('bas')):
                jambe = {'bas': float(L[j]), 'bas_i': j, 'haut': None}
            if piv_haut[j] and jambe is not None and jambe.get('haut') is None and j > jambe['bas_i'] and H[j] > jambe['bas']:
                jambe['haut'] = float(H[j]); jambe['haut_i'] = j; jambe['utilisee'] = False
        if en_position is not None:
            t = en_position
            touche_stop = float(g.bid_l.iloc[i]) <= t['stop']
            touche_obj = float(g.bid_h.iloc[i]) >= t['objectif']
            if touche_stop or touche_obj:
                prix = t['stop'] if touche_stop else t['objectif']
                motif = 'stop' if touche_stop else 'objectif'
                ret = prix / t['entree'] - 1
                trades.append({**t, 'sortie': prix, 'motif': motif, 'ret': ret, 'R': ret / t['risque']})
                en_position = None
            continue
        if jambe is not None and jambe.get('haut') is not None and not jambe.get('utilisee') and i > jambe['haut_i'] + 5:
            niveau = jambe['haut'] - 0.382 * (jambe['haut'] - jambe['bas'])
            if L[i] <= niveau <= C[i]:
                entree = float(g.ask_c.iloc[i]); stop = jambe['bas']; risque = (entree - stop) / entree
                if risque > 0:
                    en_position = {'date': str(g.ts.iloc[i]), 'annee': str(g.ts.iloc[i])[:4], 'mois': mois,
                                   'entree': entree, 'stop': stop, 'objectif': entree + 3 * (entree - stop), 'risque': risque}
                    jambe['utilisee'] = True
    # fin de segment: cloture forcee au dernier bid
    if en_position is not None:
        t = en_position; prix = float(g.c.iloc[-1])
        ret = prix / t['entree'] - 1
        trades.append({**t, 'sortie': prix, 'motif': 'fin_segment', 'ret': ret, 'R': ret / t['risque']})
T = pd.DataFrame(trades)

def bilan(df, slip_bp):
    r = df.copy()
    r['R_net'] = r.R - (slip_bp / 10000.0) / r.risque
    gains = float(r.R_net[r.R_net > 0].sum()); pertes = float(-r.R_net[r.R_net < 0].sum())
    t, p = stats.ttest_1samp(r.R_net, 0.0, alternative='greater') if len(r) > 2 else (np.nan, np.nan)
    eq = np.cumprod(1 + r.R_net.values * 0.005)
    annees = max(1, r.annee.nunique())
    sharpe = float(r.R_net.mean() / r.R_net.std() * np.sqrt(len(r) / annees)) if r.R_net.std() > 0 else 0.0
    return {'n': int(len(r)), 'esperance_R': round(float(r.R_net.mean()), 4), 'total_R': round(float(r.R_net.sum()), 1),
            'pf': round(gains / pertes, 3) if pertes > 0 else None, 'win_pct': round(float((r.R_net > 0).mean() * 100), 1),
            'total_pct_compte_risque0.5': round(float((eq[-1] - 1) * 100), 2),
            'dd_pct_compte_risque0.5': round(float((pd.Series(eq) / pd.Series(eq).cummax() - 1).min() * 100), 2),
            't': round(float(t), 3), 'p': float(p), 'sharpe_annuel_approx': round(sharpe, 3)}

# Buy & hold sur memes segments (mid, par mois contigu)
bh = {}
for mois, g in G.groupby('mois'):
    bh[mois] = float(np.log(g.c.iloc[-1] / g.o.iloc[0]))
bh_par_annee = {}
for mois, v in bh.items(): bh_par_annee.setdefault(mois[:4], []).append(v)
bh_total = float(np.exp(sum(bh.values())) - 1) * 100
bh_annee = {a: round(float(np.exp(sum(v)) - 1) * 100, 2) for a, v in bh_par_annee.items()}

res = {'test': 'FIBO-126', 'trades': int(len(T)), 'motifs': T.motif.value_counts().to_dict() if len(T) else {},
       'scenarios_slippage': {f"{s}bp": bilan(T, s) for s in [0, 2, 5]} if len(T) else {},
       'par_annee_0bp': {}, 'buy_and_hold_memes_segments': {'total_pct': round(bh_total, 2), 'par_annee_pct': bh_annee}}
for a, g in T.groupby('annee'): res['par_annee_0bp'][a] = bilan(g, 0)
b = res['scenarios_slippage'].get('0bp', {})
annees_ok = [a for a, v in res['par_annee_0bp'].items() if v['n'] >= 20]
criteres = {'n>=100': b.get('n', 0) >= 100, 'esperance_R>0': b.get('esperance_R', -1) > 0,
            'pf>1': (b.get('pf') or 0) > 1, 'compte>0': b.get('total_pct_compte_risque0.5', -1) > 0, 'sharpe>0': b.get('sharpe_annuel_approx', -1) > 0,
            'compte>buy_and_hold': b.get('total_pct_compte_risque0.5', -1e9) > bh_total,
            'annees_positives>=moitie': (sum(1 for a in annees_ok if res['par_annee_0bp'][a]['total_R'] > 0) >= max(1, len(annees_ok) / 2)) if annees_ok else False,
            'p<0.000397': b.get('p', 1) < 0.05 / 126}
res['criteres'] = criteres
res['verdict'] = 'SURVIT (non valide, forward demo requis)' if all(criteres.values()) else 'REJETEE'
T.to_csv(O / 'fibo126_trades.csv', index=False)
(O / 'fibo126_resultats.json').write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
