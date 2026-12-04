#!/usr/bin/env python3
"""CHALLENGE-127: execution unique selon SPEC_CHALLENGE_127.json (sha e41810e4)."""
import json, sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from prop_moteur import O

T = pd.read_csv(O / 'orb125_trades.csv', parse_dates=['date'])
T['R_net'] = (T.ret_brut - 0.0002) / (T.risque_pct / 100.0)
jour = (T.R_net * 0.005).groupby(T.date.dt.date).sum()  # P&L fraction du capital initial, risque 0,5%/R
dates = list(jour.index); pnl = jour.values
n = len(pnl)

def simule(cible, dd_max, deux_phases=False):
    res = []
    for s in range(n):
        eq = 0.0; pic_bas = 0.0; phase = 1; jours = 0; issue = 'inacheve'; duree = None
        for i in range(s, n):
            eq += pnl[i]; jours += 1
            pic_bas = min(pic_bas, eq)
            if eq <= dd_max: issue = 'echec_dd'; break
            cible_phase = cible if phase == 1 else 0.05
            if eq >= cible_phase:
                if deux_phases and phase == 1:
                    phase = 2; eq = 0.0; pic_bas = 0.0; continue
                issue = 'passe'; duree = jours; break
        res.append({'debut': str(dates[s]), 'issue': issue, 'jours': duree})
    return pd.DataFrame(res)

def resume(df, nom):
    term = df[df.issue != 'inacheve']
    passe = df[df.issue == 'passe']
    return {'reglement': nom, 'fenetres': int(len(df)), 'terminees': int(len(term)),
            'passe': int(len(passe)), 'echec_dd': int((df.issue == 'echec_dd').sum()), 'inachevees': int((df.issue == 'inacheve').sum()),
            'p_passe_sur_terminees_pct': round(float(len(passe) / len(term) * 100), 1) if len(term) else None,
            'p_passe_sur_toutes_pct': round(float(len(passe) / len(df) * 100), 1),
            'duree_mediane_jours_ouvres': int(passe.jours.median()) if len(passe) else None,
            'duree_mediane_mois_approx': round(float(passe.jours.median() / 21), 1) if len(passe) else None,
            'passe_en_12_mois_pct_des_passages': round(float((passe.jours <= 252).mean() * 100), 1) if len(passe) else None}

ftmo = simule(0.10, -0.10, deux_phases=True)
t5 = simule(0.10, -0.06, deux_phases=False)
res = {'test': 'CHALLENGE-127', 'jours_de_trade': n, 'periode': f"{dates[0]} -> {dates[-1]}",
       'pire_jour_pct': round(float(pnl.min() * 100), 3), 'meilleur_jour_pct': round(float(pnl.max() * 100), 3),
       'ftmo_2step': resume(ftmo, 'FTMO 2-Step 10/5, DD -10 statique'),
       'the5ers_pause': resume(t5, 'The5ers cible 10, DD -6 statique, pause jour')}
for cle in ['ftmo_2step', 'the5ers_pause']:
    r = res[cle]
    r['critere_passage_40pct'] = (r['p_passe_sur_terminees_pct'] or 0) >= 40
    r['critere_duree_12_mois'] = (r['duree_mediane_mois_approx'] or 99) <= 12
res['verdict'] = ('CANDIDAT CHALLENGE RETENU' if any(res[c]['critere_passage_40pct'] and res[c]['critere_duree_12_mois'] for c in ['ftmo_2step', 'the5ers_pause'])
                 else 'REJETE comme vehicule challenge')
(O / 'challenge127_resultats.json').write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
