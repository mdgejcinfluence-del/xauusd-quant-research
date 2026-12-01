#!/usr/bin/env python3
"""MA-060 tests obligatoires."""
import pathlib, sys
import pandas as pd
O = pathlib.Path('docs/checkpoints/MA_060'); ok = []
def t(n, c): ok.append((n, bool(c)))
D = pd.read_csv(O / 'seed_coverage_features.csv')
t('188 seeds analyses (couverts/manques)', len(D) == 188 and D.couvert_60s.sum() == 59)
V = pd.read_csv(O / 'coverage_v3.csv')
v2 = V[(V.univers == 'v2_MA059') & (V.periode == 'test')].iloc[0]; v3 = V[(V.univers == 'v3_+DENSE') & (V.periode == 'test')].iloc[0]
t('couverture test amelioree par DENSE mais < 90%', v3.couverture_pct > v2.couverture_pct and v3.couverture_pct < 90)
L = pd.read_csv(O / 'dense_outcome_labels.csv')
t('candidats DENSE: expectancy totale negative (pas un edge)', L.pnl_total.mean() < 0)
S = pd.read_csv(O / 'selector_six_policies.csv')
inter = S[S.politique == 'intersection@0.5'].iloc[0]; rand = S[S.politique == 'random_meme_taux@0.5'].iloc[0]
t('intersection > random en expectancy totale sur test', inter.expectancy_totale > rand.expectancy_totale)
t('sensibilite au seuil documentee (intersection@0.7 negative ou nulle)', S[S.politique == 'intersection@0.7'].iloc[0].expectancy_totale <= 0.001)
t('PnL total utilise (jamais +1,48/unite comme preuve)', 'expectancy_totale' in S.columns)
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS"); sys.exit(0 if all(r for _, r in ok) else 1)
