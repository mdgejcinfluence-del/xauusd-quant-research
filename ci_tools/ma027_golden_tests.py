#!/usr/bin/env python3
"""MA-027: tests de reference (golden tests) de REF-C sur series M1
synthetiques — cas unitaires construits pour exercer chaque regle du
code source (ci_tools/ma023_backtest.py, scenario C). Aucune donnee
de marche, aucun backtest."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from ma023_backtest import simulate

OUT = pathlib.Path('docs/checkpoints/MA_027/GOLDEN_TESTS'); OUT.mkdir(parents=True, exist_ok=True)

def bars(prix, debut='2026-04-06 02:00'):
    idx = pd.date_range(debut, periods=len(prix), freq='1min')
    m = pd.Series(prix, index=idx, dtype=float)
    return pd.DataFrame({'bid': m - 0.01, 'ask': m + 0.01})

def rampe(depart, arrivee, n):
    return [depart + (arrivee - depart) * i / max(n - 1, 1) for i in range(n)]

resultats = []
def cas(nom, attendu, obtenu, verdict):
    resultats.append({'cas': nom, 'attendu': attendu, 'obtenu': obtenu, 'verdict': verdict})
    print(nom, verdict, '|', obtenu)

# CAS 1: repli 30min puis retournement plat -> entree ACHAT, puis hausse -> liquidation a la cible
p = rampe(100.0, 99.80, 29) + [99.80] * 4 + rampe(99.80, 99.90, 10) + [99.90] * 10
r = simulate(bars(p), 'C')
cas('GT-01 entree + liquidation cible', '1 panier ferme, pnl >= +3,7bp',
    f"{len(r)} panier(s), pnl={r[0]['pnl_bp']:.1f}bp, ouvert={r[0]['ouvert']}" if r else 'aucun',
    'PASS' if r and not r[0]['ouvert'] and r[0]['pnl_bp'] >= 3.7 else 'FAIL')

# CAS 2: derive continue -> renforcements jusqu au plafond 5 puis stop panier -60bp
p = rampe(100.0, 99.80, 29) + [99.80] * 4 + rampe(99.80, 98.60, 120) + [98.60] * 5
r = simulate(bars(p), 'C')
cas('GT-02 plafond 5 + stop -60bp', 'panier stoppe, positions <= 5, stop=True',
    f"{len(r)} panier(s), positions={len(r[0]['pos'])}, stop={r[0].get('stop')}, pnl={r[0]['pnl_bp']:.1f}bp" if r else 'aucun',
    'PASS' if r and r[0].get('stop') and len(r[0]['pos']) <= 5 else 'FAIL')

# CAS 3: meme repli hors fenetre serveur (nuit UTC) -> aucune entree
p = rampe(100.0, 99.80, 29) + [99.80] * 4 + rampe(99.80, 99.90, 10)
r = simulate(bars(p, debut='2026-04-06 21:00'), 'C')
cas('GT-03 hors fenetre 04h-19h serveur', '0 panier', f'{len(r)} panier(s)',
    'PASS' if len(r) == 0 else 'FAIL')

# CAS 4: entree puis prix plat jusqu a la fin -> panier ouvert/censure, jamais compte comme gain
p = rampe(100.0, 99.80, 29) + [99.80] * 30
r = simulate(bars(p), 'C')
cas('GT-04 panier ouvert en fin de serie', '1 panier ouvert=1',
    f"{len(r)} panier(s), ouvert={r[0]['ouvert']}, pnl latent={r[0]['pnl_bp']:.1f}bp" if r else 'aucun',
    'PASS' if r and r[0]['ouvert'] == 1 else 'FAIL')

# CAS 5: aucun repli (prix plat) -> aucune entree
r = simulate(bars([100.0] * 80), 'C')
cas('GT-05 pas de repli, pas d entree', '0 panier', f'{len(r)} panier(s)',
    'PASS' if len(r) == 0 else 'FAIL')

(OUT / 'GOLDEN_TEST_RESULTS.json').write_text(json.dumps(resultats, indent=1, ensure_ascii=False))
print('verdict global:', 'PASS' if all(x['verdict'] == 'PASS' for x in resultats) else 'FAIL')
