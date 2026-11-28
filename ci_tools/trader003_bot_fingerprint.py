#!/usr/bin/env python3
"""MISSION 014 (gele seq558): empreintes algorithmiques depuis le releve
certifie. Aucun tick requis: signatures temporelles, tailles, etats."""
import csv, json, pathlib, datetime as dt
import numpy as np
from collections import Counter

OUT = pathlib.Path('docs/checkpoints/TRADER_003_014'); OUT.mkdir(parents=True, exist_ok=True)
fmt = '%Y.%m.%d %H:%M:%S'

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

    sec_open = Counter(t['o'].second for t in trades); sec_close = Counter(t['c'].second for t in trades)
    min_open = Counter(t['o'].minute for t in trades)
    # temporisation apres liquidation: temps entre cloture d'un episode et ouverture du suivant
    gaps = []
    for a, b in zip(eps, eps[1:]):
        gaps.append((min(t['o'] for t in b) - max(t['c'] for t in a)).total_seconds() / 60)
    # tailles selon profondeur
    by_depth = {}
    for g in eps:
        for i, t in enumerate(sorted(g, key=lambda x: x['o'])): by_depth.setdefault(i, []).append(t['size'])
    sizing = {str(d): {'n': len(v), 'mediane': float(np.median(v)), 'valeurs': dict(Counter(v))} for d, v in sorted(by_depth.items()) if len(v) >= 5}
    # stabilite temporelle des parametres
    def params(sub):
        sp, ex = [], []
        for g in sub:
            if len(g) > 1 and len({t['type'] for t in g}) == 1:
                s = 1 if g[0]['type'] == 'buy' else -1
                gs = sorted(g, key=lambda x: x['o'])
                sp += [s * (gs[i-1]['open_price'] - gs[i]['open_price']) / gs[i]['open_price'] * 10000 for i in range(1, len(gs))]
            vol = sum(t['size'] for t in g); wa = sum(t['size'] * t['open_price'] for t in g) / vol
            s = 1 if g[0]['type'] == 'buy' else -1; cw = sum(t['size'] * t['close_price'] for t in g) / vol
            ex.append(s * (cw - wa) / wa * 10000)
        return {'pas_median_bp': float(np.median(sp)) if sp else None, 'objectif_median_bp': float(np.median(ex))}
    mid = len(eps) // 2
    # chevauchement de paniers: episodes simultanes?
    interv = sorted([(min(t['o'] for t in g), max(t['c'] for t in g)) for g in eps])
    overlap = sum(1 for i in range(1, len(interv)) if interv[i][0] < interv[i-1][1])
    # heures UTC+2 (heure du releve elle-meme)
    heures = Counter(min(t['o'] for t in g).hour for g in eps)
    out = {'secondes_ouverture_top': sec_open.most_common(6), 'secondes_cloture_top': sec_close.most_common(6),
           'part_ouvertures_minute_0_sur_59': None,
           'minutes_ouverture_top': min_open.most_common(6),
           'delai_apres_liquidation_min': {'mediane': float(np.median(gaps)), 'p25': float(np.percentile(gaps, 25)), 'part_moins_5min': float(np.mean(np.array(gaps) < 5))},
           'tailles_par_profondeur': sizing,
           'parametres_premiere_moitie': params(eps[:mid]), 'parametres_seconde_moitie': params(eps[mid:]),
           'episodes_simultanes_detectes': int(overlap), 'n_episodes': len(eps),
           'heures_premiere_entree_serveur_utcplus2': dict(sorted(heures.items())),
           'liquidations_totales_part_meme_seconde': float(np.mean([len({t['close_time'] for t in g}) == 1 for g in eps]))}
    (OUT / 'BOT_FINGERPRINT.json').write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))

if __name__ == '__main__':
    main()
