#!/usr/bin/env python3
"""MA-044: evaluation des filtres de premiere entree (metriques imposees,
aucune optimisation du P&L). Recall mesure sur les entrees reelles
testables appariees a un signal; les filtres s'appliquent aux features
du signal (et, pour le recall conditionnel, a celles de l'entree reelle
la plus proche lorsque le signal apparie existe)."""
import json, pathlib
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_044')
R = pd.read_csv(O / 'real_entry_features.csv', parse_dates=['open_utc']); R = R[R.testable == True]
S = pd.read_csv(O / 'simulated_signals.csv', parse_dates=['time_utc'])
N = pd.read_csv(O / 'negative_candidates.csv', parse_dates=['time_utc'])
M = pd.read_csv(O / 'matched_signals.csv', parse_dates=['time_utc'])
def appariement():
    paires = []
    for _, r in R.iterrows():
        memes = S[(S.date == r.date) & (S.side == r.side)]
        if not len(memes): paires.append((r, None)); continue
        ecarts = abs((memes.time_utc - r.open_utc).dt.total_seconds())
        paires.append((r, memes.loc[ecarts.idxmin()]) if ecarts.min() <= 900 else (r, None))
    return paires
P_ = appariement()
base_app = [p for _, p in P_ if p is not None]
FILTRES = {
 'BASE_MA043': lambda f, r: True,
 'SESSION_05_19': lambda f, r: 5 <= f['heure_serveur'] < 19,
 'SESSION_04_20': lambda f, r: 4 <= f['heure_serveur'] < 20,
 'ZSCORE_2.2': lambda f, r: abs(f['zscore_20m']) >= 2.2,
 'ZSCORE_2.5': lambda f, r: abs(f['zscore_20m']) >= 2.5,
 'DEVIATION_4USD': lambda f, r: abs(f['distance_to_ema_20m_usd']) >= 4.0,
 'IMPULSION_FORTE': lambda f, r: abs(f['return_3m_usd']) >= 2.0,
 'RALENTISSEMENT': lambda f, r: (f['return_3m_usd'] * f['return_15m_usd'] < 0) or abs(f['return_3m_usd']) < abs(f['return_15m_usd']) / 5,
 'VOL60_BASSE': lambda f, r: f['realized_vol_60m_usd'] <= 1.5,
 'RETOURNEMENT_3M': lambda f, r: (f['side'] == 'buy' and f['return_3m_usd'] > 0) or (f['side'] == 'sell' and f['return_3m_usd'] < 0),
 'SPREAD_BAS': lambda f, r: f['spread_usd'] <= 0.5,
 'ZSCORE_2.2+SESSION': lambda f, r: abs(f['zscore_20m']) >= 2.2 and 5 <= f['heure_serveur'] < 19,
}
resultats = []
for nom, filtre in FILTRES.items():
    gardes = [p for _, p in P_ if p is not None and filtre(p, None)]
    recall = len(gardes) / len(R) if len(R) else 0
    neg_gardes = sum(1 for _, s in N.iterrows() if filtre(s, None)) if len(N) else 0
    resultats.append({'filtre': nom, 'real_entry_recall': round(recall, 3),
                      'faux_positifs_restants': int(neg_gardes), 'faux_positifs_base': int(len(N)),
                      'false_positive_reduction_pct': round((1 - neg_gardes / len(N)) * 100, 1) if len(N) else None,
                      'signaux_apparies_conserves': len(gardes)})
res = pd.DataFrame(resultats)
ap = pd.DataFrame(base_app)
res['median_time_error_s'] = round(float(M.ecart_s.median()), 0) if len(M) else None
res['side_match_rate'] = 1.0  # appariement impose a meme sens par construction
res['basket_count_ratio'] = round(len(S) / max(len(R), 1), 2)
res.to_csv(O / 'trigger_candidate_results.csv', index=False)
print(res.to_string())
print(f"entrees testables={len(R)} appariees base={len(base_app)} negatifs={len(N)}")
