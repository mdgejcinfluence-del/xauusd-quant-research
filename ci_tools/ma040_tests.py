#!/usr/bin/env python3
"""MA-040 controles automatiques (section 21): echouent sur tout ecart
non explique. Tolerances explicites: 0,01 USC (arrondis du releve)."""
import json, pathlib, sys
import pandas as pd
R = pathlib.Path('docs/checkpoints/MA_040')
T = pd.read_csv(R/'02_HFM_RECONSTRUCTION/trade_ledger.csv')
B = pd.read_csv(R/'02_HFM_RECONSTRUCTION/balance_ledger.csv')
S = json.loads((R/'02_HFM_RECONSTRUCTION/RECONSTRUCTION_STATS.json').read_text())
ok = []
def t(n, c): ok.append((n, bool(c)))
t('positions=374', len(T) == 374)
t('buy172 sell202', (T.type == 'buy').sum() == 172 and (T.type == 'sell').sum() == 202)
t('pnl 7323,59 a 0,01', abs(T.profit.sum() - 7323.59) < 0.01)
t('identite prix x lots x 100 (max<0,01)', T.ecart_identite_usc.max() < 0.011)
t('T: 75/281/16/2', T.T_code.value_counts().to_dict() == {3: 281, 1: 75, 4: 16, 6: 2})
t('balance 10103,72', abs(B.montant.sum() - 10103.72) < 0.01)
t('identite comptable 17427,31', abs(B.montant.sum() + T.profit.sum() - 17427.31) < 0.01)
t('tickets = CSV certifie', S['tickets_identiques'])
t('o uniques sans doublon', T.o_id.nunique() == 374)
tl = pd.read_csv(R/'03_CONCURRENCY/position_timeline.csv')
t('max 11 simultanees', tl.total_ouverts.max() == 11)
w = pd.read_csv(R/'03_CONCURRENCY/overlap_windows.csv')
t('7 fenetres mixtes', len(w) == 7)
reg = pd.read_csv('docs/checkpoints/MA_039/FINANCIAL_REGISTER_REF_C.csv')
t('MA-028/38: 4045 paniers reconciles', len(reg) == 4045 and reg.categorie.value_counts().sum() == 4045)
import subprocess
main = subprocess.run(['git', 'rev-parse', 'main'], capture_output=True, text=True).stdout.strip()
t('main inchangee 98bfd359', main == '98bfd359bac34a0f62ced3eaca9975877a6f235d')
for n, r in ok: print(('PASS' if r else 'FAIL'), n)
print(f"{sum(r for _, r in ok)}/{len(ok)} PASS")
sys.exit(0 if all(r for _, r in ok) else 1)
