#!/usr/bin/env python3
"""Etude intrajournaliere descriptive: USTECH (1min 2022-2026) et
USDJPY (M1 2022-2026). Aucun test de strategie."""
import glob, json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import O
EDGE = O
def charger_ustech():
    fichiers = sorted(glob.glob(str(EDGE / 'USTECH/BARS1_USATECH_*.csv.gz')))
    D = pd.concat([pd.read_csv(f, parse_dates=['ts'], usecols=['ts', 'o', 'h', 'l', 'c', 'vol']) for f in fichiers])
    return D.drop_duplicates('ts').sort_values('ts')
def charger_jpy():
    fichiers = sorted(glob.glob(str(EDGE / 'bars/BARS_USDJPY_*.csv.gz')))
    frames = []
    for f in fichiers:
        d = pd.read_csv(f, usecols=['ts', 'bid_c', 'ask_c'], parse_dates=['ts'])
        d['c'] = (d.bid_c + d.ask_c) / 2; frames.append(d[['ts', 'c']])
    return pd.concat(frames).drop_duplicates('ts').sort_values('ts')
def etude_intra(nom, D):
    D['et'] = D.ts.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
    D['heure'] = D.et.dt.hour; D['min'] = D.et.dt.hour * 60 + D.et.dt.minute
    D['date'] = D.et.dt.date.astype(str)
    D['r'] = np.log(D.c / D.c.shift(1))
    g = D.groupby('heure').r
    par_heure = {str(h): {'rendement_moy_bp': round(float(v.mean() * 10000), 2), 'vol_bp': round(float(v.std() * 10000), 1), 'part_volatilite_pct': None} for h, v in g}
    var_tot = D.r.var() * len(D)
    for h, v in g: par_heure[str(h)]['part_volatilite_pct'] = round(float(v.var() * len(v) / var_tot * 100), 1)
    # decomposition seance RTH 9h30-16h vs hors seance (indices); pour JPY on garde les memes blocs a titre de repere
    jour = D.groupby('date').agg(o570=('c', 'first'))
    piv = D.pivot_table(index='date', columns=None, values='c', aggfunc='first')
    premier = D.groupby('date').c.first(); dernier = D.groupby('date').c.last()
    rth = D[(D['min'] >= 570) & (D['min'] < 960)]
    ouv = rth.groupby('date').c.first(); clo = rth.groupby('date').c.last()
    J = pd.DataFrame({'premier': premier, 'dernier': dernier, 'ouv_rth': ouv, 'clo_rth': clo}).dropna()
    ret_nuit = np.log(J.ouv_rth / J.dernier.shift(1)); ret_seance = np.log(J.clo_rth / J.ouv_rth); ret_apres = np.log(J.dernier / J.clo_rth)
    out = {'marche': nom, 'jours': int(len(J)),
           'par_heure': par_heure,
           'decomposition_cumulee_pct': {'hors_seance_avant_9h30': round(float(ret_nuit.sum() * 100), 1),
                                         'seance_9h30_16h': round(float(ret_seance.sum() * 100), 1),
                                         'apres_16h': round(float(ret_apres.sum() * 100), 1)},
           'rendement_moyen_par_bloc_bp': {'nuit': round(float(ret_nuit.mean() * 10000), 2), 'seance': round(float(ret_seance.mean() * 10000), 2), 'apres': round(float(ret_apres.mean() * 10000), 2)}}
    print(nom, out['decomposition_cumulee_pct'], out['rendement_moyen_par_bloc_bp'], flush=True)
    return out
res = {'USTECH': etude_intra('USTECH', charger_ustech()), 'USDJPY': etude_intra('USDJPY', charger_jpy())}
ancien = json.loads((O / 'etude_marches.json').read_text())
ancien['intrajournalier'] = res
(O / 'etude_marches.json').write_text(json.dumps(ancien, indent=1, default=str))
print('INTRA TERMINE')
