#!/usr/bin/env python3
"""TRADER-003 Phase 2 (seq549): reconstruction des sequences comportementales.
Les tickets ne sont pas des decisions independantes: groupes = composantes
connexes de positions qui se chevauchent dans le temps (memes fenetres),
avec direction, construction (ajouts a prix declinant/remontant), issue."""
import csv, json, pathlib
from collections import Counter, defaultdict

R = pathlib.Path('docs/checkpoints/TRADER_003')
fmt = '%Y.%m.%d %H:%M:%S'
import datetime as dt

def P(s): return dt.datetime.strptime(s, fmt)

def main():
    trades = list(csv.DictReader(open(R / 'trades_certified.csv')))
    for t in trades:
        t['size'] = float(t['size']); t['open_price'] = float(t['open_price']); t['close_price'] = float(t['close_price'])
        t['profit'] = float(t['profit']); t['o'] = P(t['open_time']); t['c'] = P(t['close_time'])
    trades.sort(key=lambda t: t['o'])
    # composantes connexes par chevauchement temporel
    episodes, cur, cur_end = [], [], None
    for t in trades:
        if cur and t['o'] > cur_end:
            episodes.append(cur); cur, cur_end = [], None
        cur.append(t); cur_end = max(cur_end or t['c'], t['c'])
    if cur: episodes.append(cur)
    eps = []
    for i, g in enumerate(episodes):
        dirs = {t['type'] for t in g}
        first = min(g, key=lambda t: t['o'])
        adds_declining = None
        if len(g) > 1 and len(dirs) == 1:
            ps = [t['open_price'] for t in sorted(g, key=lambda t: t['o'])]
            if first['type'] == 'buy': adds_declining = all(ps[j] <= ps[j-1] + 1e-9 for j in range(1, len(ps)))
            else: adds_declining = all(ps[j] >= ps[j-1] - 1e-9 for j in range(1, len(ps)))
        eps.append({'episode': i + 1, 'debut': min(t['open_time'] for t in g), 'fin': max(t['close_time'] for t in g),
                    'n_positions': len(g), 'directions': sorted(dirs), 'volume_total': round(sum(t['size'] for t in g), 2),
                    'profit_groupe_usc': round(sum(t['profit'] for t in g), 2),
                    'ajouts_dans_le_sens_contraire_au_prix': adds_declining,
                    'duree_max_s': max((t['c'] - t['o']).total_seconds() for t in g)})
    dossier = {
      'n_episodes_reconstruits': len(eps), 'n_trades': len(trades),
      'episodes_multi_positions': sum(1 for e in eps if e['n_positions'] > 1),
      'distribution_taille_episode': dict(Counter(e['n_positions'] for e in eps)),
      'episodes_mixtes_buy_sell': sum(1 for e in eps if len(e['directions']) > 1),
      'episodes_avec_ajouts_contre_prix': sum(1 for e in eps if e['ajouts_dans_le_sens_contraire_au_prix']),
      'episodes_ajouts_monotones_evalues': sum(1 for e in eps if e['ajouts_dans_le_sens_contraire_au_prix'] is not None),
      'profit_par_episode': {'gagnants': sum(1 for e in eps if e['profit_groupe_usc'] > 0),
                             'perdants': sum(1 for e in eps if e['profit_groupe_usc'] < 0)},
      'durees_trades_s': {'mediane': sorted((t['c'] - t['o']).total_seconds() for t in trades)[len(trades)//2],
                          'p90': sorted((t['c'] - t['o']).total_seconds() for t in trades)[int(len(trades)*0.9)],
                          'max': max((t['c'] - t['o']).total_seconds() for t in trades)},
      'volumes': dict(Counter(t['size'] for t in trades)),
      'heures_ouverture': dict(Counter(t['o'].hour for t in trades)),
      'plus_gros_episodes': sorted(eps, key=lambda e: -e['n_positions'])[:8],
      'episodes': eps}
    (R / 'TRADER_BEHAVIORAL_DOSSIER.json').write_text(json.dumps(dossier, indent=1, ensure_ascii=False))
    for k in ('n_episodes_reconstruits', 'episodes_multi_positions', 'distribution_taille_episode', 'episodes_mixtes_buy_sell',
              'episodes_avec_ajouts_contre_prix', 'episodes_ajouts_monotones_evalues', 'profit_par_episode', 'durees_trades_s', 'volumes'):
        print(k, '=', dossier[k])

if __name__ == '__main__':
    main()
