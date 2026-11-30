#!/usr/bin/env python3
"""MA-043 Mode A: reconstruction des paniers reels du releve HFM.
Cle de panier (symbol, T, side): une position rejoint le panier actif
de sa cle si elle ouvre avant sa liquidation complete; sinon nouveau
panier. Aucune fusion entre T ou directions differents. Exceptions
DCA (renforcement non adverse) documentees, jamais masquees."""
import pathlib
import numpy as np, pandas as pd

R = pathlib.Path('docs/checkpoints/MA_040'); O = pathlib.Path('docs/checkpoints/MA_043'); O.mkdir(parents=True, exist_ok=True)
T = pd.read_csv(R/'02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time', 'close_time'])
T['symbol'] = 'XAUUSDc'; T['sens'] = np.where(T.type == 'buy', 1, -1)
paniers = []; exceptions = []
for (sym, code, side), g in T.groupby(['symbol', 'T_code', 'type']):
    g = g.sort_values('open_time'); actif = None
    for _, r in g.iterrows():
        if actif is None or r.open_time > actif['close_max']:
            if actif: paniers.append(actif)
            actif = {'flow_id': f'T{int(code)}', 'side': side, 'positions': [], 'close_max': r.close_time}
        else:
            prev = actif['positions'][-1]
            adverse = r.sens * (prev['open_price'] - r.open_price)  # >0 si prix plus defavorable... signe verifie ci-dessous
            ecart = -r.sens * (r.open_price - prev['open_price'])  # distance adverse en USD (>=0 si contre)
            if ecart < -0.01:
                exceptions.append({'ticket': int(r.ticket), 'flow_id': f'T{int(code)}', 'side': side,
                                   'ecart_usd_vs_precedente': round(float(ecart), 2),
                                   'motif': 'renforcement_non_adverse (prix favorable ou egal)'})
        actif['positions'].append(r); actif['close_max'] = max(actif['close_max'], r.close_time)
    if actif: paniers.append(actif)
lignes = []; assignes = 0
for i, p in enumerate(paniers, 1):
    pos = p['positions']; assignes += len(pos)
    vol = np.array([x['size'] for x in pos]); pe = np.array([x.open_price for x in pos]); ps = np.array([x.close_price for x in pos])
    pm_e = float((vol * pe).sum() / vol.sum()); pm_s = float((vol * ps).sum() / vol.sum())
    sens = 1 if p['side'] == 'buy' else -1
    ecarts_prix = [float(-sens * (pos[k].open_price - pos[k-1].open_price)) for k in range(1, len(pos))]
    ecarts_temps = [float((pos[k].open_time - pos[k-1].open_time).total_seconds() / 60) for k in range(1, len(pos))]
    lignes.append({'basket_id': f'{p["flow_id"]}-{p["side"][:1].upper()}-{i:03d}', 'flow_id': p['flow_id'], 'side': p['side'],
                   'n_positions': len(pos), 'open_first': min(x.open_time for x in pos), 'open_last': max(x.open_time for x in pos),
                   'close_first': min(x.close_time for x in pos), 'close_last': max(x.close_time for x in pos),
                   'volume_total': round(float(vol.sum()), 2), 'prix_moyen_pondere_entree': round(pm_e, 3),
                   'prix_moyen_pondere_sortie': round(pm_s, 3), 'edge_sortie_usd': round(float(sens * (pm_s - pm_e)), 3),
                   'profit_net_usc': round(float(sum(x.profit for x in pos)), 2),
                   'spacing_prix_median_usd': round(float(np.median(ecarts_prix)), 3) if ecarts_prix else None,
                   'spacing_temps_median_min': round(float(np.median(ecarts_temps)), 2) if ecarts_temps else None,
                   'tickets': ';'.join(str(int(x.ticket)) for x in pos)})
B = pd.DataFrame(lignes).sort_values('open_first')
B.to_csv(O/'basket_reconstruction.csv', index=False)
pd.DataFrame(exceptions).to_csv(O/'basket_exceptions.csv', index=False)
print(f"paniers={len(B)} positions assignees={assignes}/374 exceptions={len(exceptions)}")
print(B.groupby(['flow_id', 'side']).agg(paniers=('basket_id', 'count'), positions=('n_positions', 'sum'),
      taille_med=('n_positions', 'median'), taille_max=('n_positions', 'max'), profit=('profit_net_usc', 'sum')).round(2))
multi = B[B.n_positions > 1]
print('spacing prix median BUY:', round(multi[multi.side == 'buy'].spacing_prix_median_usd.median(), 3),
      '| SELL:', round(multi[multi.side == 'sell'].spacing_prix_median_usd.median(), 3))
print('spacing temps median:', round(multi.spacing_temps_median_min.median(), 2), 'min | taille max:', B.n_positions.max())
print('edge sortie median par taille:'); print(B.groupby(pd.cut(B.n_positions, [0, 1, 3, 99], labels=['1', '2-3', '4+'])).edge_sortie_usd.median().round(3))
