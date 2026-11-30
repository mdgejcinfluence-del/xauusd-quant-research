#!/usr/bin/env python3
"""MA-042: evaluation financiere des inventaires (USD, latent, exposition)
+ controleur de portefeuille en surcouche (politiques comparees)."""
import json, pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_042')
def metriques(P, a, b):
    X = P[(P.debut >= a) & (P.debut < b)]; F = X[X.ouvert == 0]
    if len(F) == 0: return {'inventaires': int(len(X)), 'fermes': 0}
    g = F[F.pnl_usd > 0].pnl_usd.sum(); p = F[F.pnl_usd < 0].pnl_usd.sum()
    return {'inventaires': int(len(X)), 'fermes': int(len(F)), 'net_usd': round(float(F.pnl_usd.sum()), 2),
            'esperance_usd': round(float(F.pnl_usd.mean()), 4),
            'stress_esperance_usd': round(float(F.pnl_usd.mean() - 1.5 / 10000 * (F.prix_moyen * 0.01 * F.volume_total).mean()), 4),
            'profit_factor': round(float(g / -p), 3) if p < 0 else None,
            'taux_reussite_pct': round(float((F.pnl_usd > 0).mean() * 100), 1),
            'pire_latent_usd': round(float(X.dd_usd.min()), 2),
            'volume_max': round(float(X.volume_total.max()) * 0.01, 3),
            'duree_med_min': round(float(F.duree_min.median()), 1),
            'duree_max_min': round(float(X.duree_min.max()), 1),
            'latent_ouverts_usd': round(float(X[X.ouvert == 1].pnl_usd.sum()), 2)}
def controleur(P, cap_brut):
    P = P.sort_values('debut'); ouverts = []; net = 0.0; refuses = 0
    for _, b in P.iterrows():
        ouverts = [o for o in ouverts if o[0] > b.debut]
        if sum(o[1] for o in ouverts) + b.volume_total * 0.01 > cap_brut: refuses += 1; continue
        ouverts.append((b.fin, b.volume_total * 0.01))
        if b.ouvert == 0: net += b.pnl_usd
    return {'acceptes': int(len(P) - refuses), 'refuses': int(refuses), 'net_usd_mars_sept': round(float(net), 2)}
res = {}; controle = {}
for f in sorted(O.glob('09_EXPERIMENTS/PANIERS_*.csv')):
    nom = f.stem.replace('PANIERS_', '')
    P = pd.read_csv(f, parse_dates=['debut', 'fin'])
    res[nom] = {'decouverte': metriques(P, '2026-01-01', '2026-07-01'),
                'validation': metriques(P, '2026-07-01', '2026-10-01'),
                'mars_sept': metriques(P, '2026-03-01', '2026-10-01')}
    controle[nom] = {f'brut<={c}': controleur(P[P.debut >= '2026-03-01'], c) for c in (0.05, 0.08)}
(O/'09_EXPERIMENTS/FINANCIAL_EVALUATION.json').write_text(json.dumps(res, indent=1))
(O/'07_PORTFOLIO_CONTROLLER/CONTROLLER_EVAL.json').write_text(json.dumps(controle, indent=1))
for n, r in res.items():
    print(n, '| decouverte esp', r['decouverte'].get('esperance_usd'), '| validation esp', r['validation'].get('esperance_usd'),
          'PF', r['validation'].get('profit_factor'), '| mars-sept net', r['mars_sept'].get('net_usd'), 'pire latent', r['mars_sept'].get('pire_latent_usd'))
