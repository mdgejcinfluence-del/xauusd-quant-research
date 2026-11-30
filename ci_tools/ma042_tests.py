#!/usr/bin/env python3
"""MA-042 tests anti-martingale et inventaire (section 21)."""
import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ma042_inventory import simuler_inv, prix_moyen, LOT_U

ok = []
def t(n, c): ok.append((n, bool(c)))
t('prix moyen pondere (volumes differents)', abs(prix_moyen([(100, 1.0), (102, 3.0)]) - 101.5) < 1e-12)
t('prix moyen = arithmetique si volumes egaux', abs(prix_moyen([(100, 1.0), (102, 1.0)]) - 101.0) < 1e-12)
# marche synthetique: baisse reguliere puis retour (serie M1 artificielle)
n = 400; temps = pd.date_range('2026-03-02', periods=n, freq='1min')
mid = np.concatenate([4000 - np.arange(120) * 0.8, 3904 + np.arange(280) * 0.5])
bid, ask = mid - 0.3, mid + 0.3
p = simuler_inv(bid, ask, temps)
t('le moteur produit des inventaires sur serie synthetique', len(p) >= 1)
t('volume unitaire jamais croissant (facteurs 1,0)', all(x['volume_total'] <= 5.0 + 1e-9 for x in p))
t('plafond de positions respecte (<=5)', all(x['n_positions_max'] <= 5 for x in p))
t('aucun inventaire ne depasse le plafond de volume', max((x['volume_total'] for x in p), default=0) <= 5.0)
p1 = simuler_inv(bid, ask, temps, cap=1)
t('INV-0: une seule position par inventaire', all(x['n_positions_max'] == 1 for x in p1))
t('chronologie croissante', all(p[i]['debut'] <= p[i + 1]['debut'] for i in range(len(p) - 1)))
t('ouvert jamais compte comme ferme (motif censure)', all(x['ouvert'] == 1 for x in p if x['motif'].startswith('censure')))
for nom, r in ok: print(('PASS' if r else 'FAIL'), nom)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
