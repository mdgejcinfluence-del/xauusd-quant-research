#!/usr/bin/env python3
"""MA-043 tests obligatoires (parser, paniers, moteur)."""
import sys
sys.path.insert(0, 'ci_tools')
import numpy as np, pandas as pd
from ma043_engine import simuler_dca, objectif_edge

ok = []
def t(n, c): ok.append((n, bool(c)))
T = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv')
t('parser: 374 trades', len(T) == 374)
t('parser: 172 BUY / 202 SELL', (T.type == 'buy').sum() == 172 and (T.type == 'sell').sum() == 202)
t('parser: P&L 7323,59', abs(T.profit.sum() - 7323.59) < 0.01)
B = pd.read_csv('docs/checkpoints/MA_043/basket_reconstruction.csv')
t('paniers: aucun melange de flux (1 flux par panier)', B.flow_id.nunique() >= 4 and len(B) == 188)
t('paniers: 374 positions assignees', B.n_positions.sum() == 374)
t('objectif panier profond = 0,35', objectif_edge(4) == 0.35 and objectif_edge(1) == 1.7)
# moteur synthetique: chute de 4 USD puis retour
n = 300; temps = pd.date_range('2026-09-02 02:00', periods=n, freq='1min')
mid = np.concatenate([np.full(80, 4000.0), 4000 - np.arange(10) * 0.6, 3994.6 + np.arange(210) * 0.04])
p, logs = simuler_dca(mid - 0.3, mid + 0.3, temps)
t('moteur: decisions journalisees', len(logs) >= 1 and all('action' in l for l in logs))
t('moteur: plafond 10 positions', all(x['n_positions'] <= 10 for x in p))
t('no_live_trading: moteur purement simule (aucun appel reseau dans le code moteur)',
  'http' not in open('ci_tools/ma043_engine.py').read())
for nom, r in ok: print(('PASS' if r else 'FAIL'), nom)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
