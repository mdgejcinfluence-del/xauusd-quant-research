#!/usr/bin/env python3
"""ETUDE descriptive des marches (AUCUN test de strategie).
Statistiques de comportement D1 + intrajournalier USTECH/USDJPY."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import charger_D1, O
from ptf_moteur import charger_usdjpy
def moments(x):
    x = np.asarray(x, float); m = x.mean(); s = x.std()
    return {'moy_j_pct': round(float(m * 100), 4), 'vol_ann_pct': round(float(s * np.sqrt(252) * 100), 2),
            'skew': round(float((((x - m) / s) ** 3).mean()), 2), 'kurtosis_excess': round(float((((x - m) / s) ** 4).mean() - 3), 2),
            'pct_jours_hausse': round(float((x > 0).mean() * 100), 1)}
def autocorr(x, lag):
    x = np.asarray(x, float); return round(float(np.corrcoef(x[:-lag], x[lag:])[0, 1]), 3)
def variance_ratio(r, k):
    rk = np.convolve(r, np.ones(k), mode='valid')
    return round(float(np.var(rk) / (k * np.var(r))), 3)
def drawdowns(c):
    eq = c / c[0]; pic = np.maximum.accumulate(eq); dd = eq / pic - 1
    return {'dd_max_pct': round(float(dd.min() * 100), 1)}
def etude_D1(nom, D):
    D = D.reset_index(drop=True)
    c = D.c.values.astype(float)
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    r = r[1:]; dates = D.date_et.values[1:]
    out = {'marche': nom, 'periode': f"{D.date_et.iloc[0]} -> {D.date_et.iloc[-1]}", 'jours': int(len(D)),
           'prix': f"{c[0]:.1f} -> {c[-1]:.1f}", 'rendement_total_pct': round(float(c[-1] / c[0] - 1) * 100, 1),
           'quotidien': moments(r), 'autocorr': {f'lag{k}': autocorr(r, k) for k in (1, 2, 5, 10, 20)},
           'autocorr_abs_lag1': autocorr(np.abs(r), 1), 'variance_ratio': {'VR5': variance_ratio(r, 5), 'VR20': variance_ratio(r, 20)},
           **drawdowns(c)}
    # temps au-dessus de MA200 et duree des regimes
    ma = pd.Series(c).rolling(200).mean().values
    dessus = c > ma; valides = np.isfinite(ma)
    out['pct_temps_sur_MA200'] = round(float(dessus[valides].mean() * 100), 1)
    durees = []; en = 0
    for v in dessus[valides]:
        if v: en += 1
        elif en: durees.append(en); en = 0
    if en: durees.append(en)
    out['duree_moy_regime_haussier_j'] = round(float(np.mean(durees)), 1) if durees else None
    # eras
    out['eras'] = {}
    for nom_e, (d0, d1) in {'2012-2015': ('2012-01-01', '2015-12-31'), '2016-2019': ('2016-01-01', '2019-12-31'),
                            '2020-2021': ('2020-01-01', '2021-12-31'), '2022': ('2022-01-01', '2022-12-31'),
                            '2023-2026': ('2023-01-01', '2026-12-31')}.items():
        m = (dates >= d0) & (dates <= d1)
        if m.sum() > 20:
            rr = r[m]
            out['eras'][nom_e] = {'rendement_pct': round(float(np.prod(1 + rr) - 1) * 100, 1), 'vol_ann_pct': round(float(rr.std() * np.sqrt(252) * 100), 1),
                                  'pire_jour_pct': round(float(rr.min() * 100), 2), 'autocorr_lag1': autocorr(rr, 1)}
    # vol par annee
    S = pd.DataFrame({'date': dates, 'r': r}); S['an'] = S.date.str[:4]
    out['vol_par_annee'] = {a: round(float(g.r.std() * np.sqrt(252) * 100), 1) for a, g in S.groupby('an')}
    out['rendement_par_annee'] = {a: round(float(np.prod(1 + g.r) - 1) * 100, 1) for a, g in S.groupby('an')}
    # jour de semaine (0=lundi sur date ET)
    S['dow'] = pd.to_datetime(S.date).dt.dayofweek
    out['rendement_moyen_par_jour_sem_pct'] = {str(k): round(float(v * 100), 3) for k, v in S.groupby('dow').r.mean().items()}
    # comportement apres jour extreme
    for seuil, nom_s in ((0.02, 'apres_jour_-2%'), (-0.02, 'apres_jour_+2%')):
        idx = np.where(r[:-5] < seuil)[0] if seuil > 0 else np.where(r[:-5] > -seuil)[0]
        if seuil < 0: idx = np.where(r[:-5] > 0.02)[0]
        if len(idx):
            fwd = np.array([np.prod(1 + r[i + 1:i + 4]) - 1 for i in idx])
            out[nom_s] = {'n': int(len(idx)), 'rendement_moyen_3j_pct': round(float(fwd.mean() * 100), 3)}
    # RSI2 extremes en tendance (descriptif)
    cs = pd.Series(c); delta = cs.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/2, adjust=False).mean(); perte = (-delta.clip(upper=0)).ewm(alpha=1/2, adjust=False).mean()
    rsi2 = (100 - 100 / (1 + gain / perte.replace(0, np.nan))).values
    ma200 = pd.Series(c).rolling(200).mean().values
    for nom_c, cond in {'apres_RSI2<10_et_sur_MA200': (rsi2 < 10) & (c > ma200), 'inconditionnel': np.ones(len(c), bool)}.items():
        idx = np.where(cond[:-5])[0]
        if len(idx) > 5:
            fwd = np.array([c[i + 5] / c[i] - 1 for i in idx if i >= 200])
            if len(fwd): out[nom_c] = {'n': int(len(fwd)), 'rendement_moyen_5j_pct': round(float(fwd.mean() * 100), 3)}
    # pires/meilleurs jours
    ordre = np.argsort(r)
    out['pires_jours'] = [(str(dates[i]), round(float(r[i] * 100), 2)) for i in ordre[:3]]
    out['meilleurs_jours'] = [(str(dates[i]), round(float(r[i] * 100), 2)) for i in ordre[-3:][::-1]]
    return out
res = {}
DATA = {'USTECH': charger_D1('USATECHIDXUSD'), 'US500': charger_D1('USA500IDXUSD'), 'DAX': charger_D1('DEUIDXEUR'), 'USDJPY': charger_usdjpy()}
for nom, D in DATA.items():
    res[nom] = etude_D1(nom, D)
    print(nom, res[nom]['quotidien'], res[nom]['autocorr'], 'VR20', res[nom]['variance_ratio']['VR20'], 'DD', res[nom]['dd_max_pct'], flush=True)
# correlations et lead-lag
closes = {}
for nom, D in DATA.items(): closes[nom] = D.set_index('date_et')['c']
res['leadlag'] = {}
cles = list(closes)
for i, a in enumerate(cles):
    for b in cles[i + 1:]:
        J = pd.concat([closes[a], closes[b]], axis=1, join='inner').dropna()
        R = np.log(J / J.shift(1)).dropna()
        res['leadlag'][f'{a}->{b} (a auj., b demain)'] = round(float(np.corrcoef(R.iloc[:-1, 0], R.iloc[1:, 1])[0, 1]), 3)
        res['leadlag'][f'{b}->{a}'] = round(float(np.corrcoef(R.iloc[:-1, 1], R.iloc[1:, 0])[0, 1]), 3)
        res['leadlag'][f'corr {a}/{b}'] = round(float(np.corrcoef(R.iloc[:, 0], R.iloc[:, 1])[0, 1]), 3)
(O / 'etude_marches.json').write_text(json.dumps(res, indent=1, default=str))
print('ETUDE D1 TERMINEE')
