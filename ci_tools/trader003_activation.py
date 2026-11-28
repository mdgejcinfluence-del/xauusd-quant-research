#!/usr/bin/env python3
"""MISSION 015 (gele seq560): timeframe, attente, bandes de lot — releve seul."""
import csv, json, pathlib, datetime as dt
import numpy as np
from collections import Counter

OUT = pathlib.Path('docs/checkpoints/TRADER_003_015'); OUT.mkdir(parents=True, exist_ok=True)
fmt = '%Y.%m.%d %H:%M:%S'

def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])

def main():
    trades = list(csv.DictReader(open('docs/checkpoints/TRADER_003/trades_certified.csv')))
    for t in trades:
        t['o'] = dt.datetime.strptime(t['open_time'], fmt); t['c'] = dt.datetime.strptime(t['close_time'], fmt)
        for k in ('size', 'open_price', 'close_price', 'profit'): t[k] = float(t[k])
    trades.sort(key=lambda t: t['o'])
    eps, cur, end = [], [], None
    for t in trades:
        if cur and t['o'] > end: eps.append(cur); cur, end = [], None
        cur.append(t); end = max(end or t['c'], t['c'])
    if cur: eps.append(cur)
    firsts = [min(g, key=lambda t: t['o']) for g in eps]
    # (B) timeframe: concentration sur frontieres
    tf = {}
    for P in (1, 2, 3, 5, 10, 15, 30, 60):
        part = float(np.mean([f['o'].minute % P == 0 for f in firsts]))
        sec00 = float(np.mean([f['o'].second <= 1 for f in firsts]))
        tf[f'M{P}'] = {'part_frontiere': part, 'attendu_uniforme': 1.0 / P, 'ratio': part * P, 'part_secondes_0_1_premieres_entrees': sec00}
    # (C) attente
    rows = []
    for a, b in zip(eps, eps[1:]):
        rows.append({'attente_min': (min(t['o'] for t in b) - max(t['c'] for t in a)).total_seconds() / 60,
                     'profit_precedent': sum(t['profit'] for t in a), 'duree_precedente_min': (max(t['c'] for t in a) - min(t['o'] for t in a)).total_seconds() / 60,
                     'profondeur_precedente': len(a), 'heure_suivante': min(t['o'] for t in b).hour,
                     'meme_direction': b[0]['type'] == a[0]['type']})
    att = np.array([r['attente_min'] for r in rows])
    attente = {'n': len(rows), 'mediane': float(np.median(att)), 'p10': float(np.percentile(att, 10)), 'p90': float(np.percentile(att, 90)),
               'part_moins_15min': float(np.mean(att < 15)), 'part_plus_6h': float(np.mean(att > 360)),
               'spearman_profit_precedent': spearman(att, [r['profit_precedent'] for r in rows]),
               'spearman_duree_precedente': spearman(att, [r['duree_precedente_min'] for r in rows]),
               'spearman_profondeur_precedente': spearman(att, [r['profondeur_precedente'] for r in rows]),
               'part_meme_direction_suivante': float(np.mean([r['meme_direction'] for r in rows]))}
    # (D) bandes de lot
    def bande(g): return 'haute' if sorted(g, key=lambda t: t['o'])[0]['size'] >= 0.15 else 'basse'
    bandes = []
    for i, g in enumerate(eps):
        f = sorted(g, key=lambda t: t['o'])[0]
        bandes.append({'bande': bande(g), 'heure': f['o'].hour, 'direction': g[0]['type'], 'ordre': i,
                       'profit_precedent': sum(t['profit'] for t in eps[i-1]) if i else None,
                       'profondeur': len(g)})
    seq_bandes = ''.join('H' if b['bande'] == 'haute' else 'B' for b in bandes)
    lot = {'n_haute': int(sum(b['bande'] == 'haute' for b in bandes)), 'n_basse': int(sum(b['bande'] == 'basse' for b in bandes)),
           'sequence': seq_bandes,
           'part_haute_par_direction': {d: float(np.mean([b['bande'] == 'haute' for b in bandes if b['direction'] == d])) for d in ('buy', 'sell')},
           'part_haute_premiere_moitie': float(np.mean([b['bande'] == 'haute' for b in bandes[:len(bandes)//2]])),
           'part_haute_seconde_moitie': float(np.mean([b['bande'] == 'haute' for b in bandes[len(bandes)//2:]])),
           'heure_mediane_haute': float(np.median([b['heure'] for b in bandes if b['bande'] == 'haute'])),
           'heure_mediane_basse': float(np.median([b['heure'] for b in bandes if b['bande'] == 'basse'])),
           'alternances': int(sum(1 for x, y in zip(seq_bandes, seq_bandes[1:]) if x != y))}
    out = {'timeframe_frontieres': tf, 'attente': attente, 'bandes_lot': lot}
    (OUT / 'ACTIVATION_ANALYSIS.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
