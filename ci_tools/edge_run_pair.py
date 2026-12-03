#!/usr/bin/env python3
"""Teste UNE paire: apprentissage + validation pour les 34 combos
figes. Le segment TEST n'est jamais charge ici (verrou)."""
import itertools, json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge_moteur import charger, f1, f2, f34, biais_horaires, metriques, segmenter, O
paire = sys.argv[1]
D = charger(paire)
print(paire, 'barres M1:', len(D), D.ts.min(), '->', D.ts.max(), flush=True)
combos = []
for tf in ('H4', 'D1'):
    for N in (20, 55):
        for k in (2, 3): combos.append(('F1', f'{tf}_N{N}_k{k}', lambda tf=tf, N=N, k=k: f1(D, paire, tf, N, k)))
for seuil in (25, 30):
    for so in ('SMA20', 'RSI50'):
        for k in (1.5, 2.5): combos.append(('F2', f'RSI{seuil}_{so}_{k}', lambda seuil=seuil, so=so, k=k: f2(D, paire, 'RSI', seuil, so, k)))
for k in (1.5, 2.5): combos.append(('F2', f'BOLL_{k}', lambda k=k: f2(D, paire, 'BOLL', None, 'SMA20', k)))
for sess, heure, ref in (('Londres', 7, 7), ('NewYork', 13, 6)):
    for H in (4, 8):
        for k in (1.5, 2.5): combos.append(('F3', f'{sess}_H{H}_k{k}', lambda heure=heure, ref=ref, H=H, k=k: f34(D, paire, 'F3', {'heure': heure, 'ref_bars': ref, 'H': H, 'k': k})))
biais = biais_horaires(D, (7, 13, 16, 20))
for h in (7, 13, 16, 20):
    for H in (2, 4): combos.append(('F4', f'h{h}_H{H}', lambda h=h, H=H: f34(D, paire, 'F4', {'heure': h, 'H': H, 'k': 2.0}, biais=biais)))
print(paire, 'combos:', len(combos), 'biais horaires (apprentissage):', biais, flush=True)
lignes = []
for fam, nom, fn in combos:
    T = fn()
    for seg in ('apprentissage', 'validation'):
        m = metriques(segmenter(T, seg))
        lignes.append({'paire': paire, 'famille': fam, 'combo': nom, 'segment': seg,
                       **{kk: vv for kk, vv in m.items() if kk != '_T'}})
    print(paire, fam, nom, 'fait', flush=True)
R = pd.DataFrame(lignes)
R.to_csv(O / 'resultats' / f'resultats_{paire}.csv', index=False)
print(R[R.segment == 'validation'].to_string(), flush=True)
print('PAIRE TERMINEE', paire)
