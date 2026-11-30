#!/usr/bin/env python3
"""MA-041: reconstruction du compte SUIVEUR (niveau C), modele de copie
(niveau B, bornes seulement) et metriques normalisees invariantes au
ratio de copie. Aucune inference vers les lots du trader source."""
import json, pathlib
import numpy as np, pandas as pd

R = pathlib.Path('docs/checkpoints/MA_040'); O = pathlib.Path('docs/checkpoints/MA_041')
T = pd.read_csv(R/'02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time', 'close_time'])
B = pd.read_csv(R/'02_HFM_RECONSTRUCTION/balance_ledger.csv', parse_dates=['time'])
T['sens'] = np.where(T.type == 'buy', 1, -1)
T['pnl_bp_position'] = T.sens * (T.close_price / T.open_price - 1) * 10000
T['pnl_par_lot_usc'] = T.profit / T['size']  # USC par lot de 1,0: invariant au ratio de copie
T['duree_min'] = (T.close_time - T.open_time).dt.total_seconds() / 60

# Chronologie du capital suiveur: ecritures + resultats realises, solde reconstitue
ev = [(t, 'ecriture_balance', m, c) for t, m, c in zip(B.time, B.montant, B.code)]
ev += [(t, 'resultat_realise', p, '') for t, p in zip(T.close_time, T.profit)]
ev.sort(key=lambda x: x[0]); solde = 0.0; lignes = []
for t, nature, m, code in ev:
    avant = solde; solde += m
    lignes.append({'instant': t, 'nature': nature, 'montant_usc': m, 'code': code,
                   'solde_avant_usc': round(avant, 2), 'solde_apres_usc': round(solde, 2)})
CAP = pd.DataFrame(lignes)
CAP.to_csv(O/'01_CAPITAL_RECONSTRUCTION/capital_timeline.csv', index=False)
credits = B[B.montant > 0]; debits = B[B.montant < 0]
resume = {'solde_final_reconstitue_usc': float(solde), 'credits_total_usc': float(credits.montant.sum()),
          'debits_total_usc': float(debits.montant.sum()), 'pnl_trades_usc': float(T.profit.sum()),
          'credits_detail': credits[['time', 'code', 'montant']].astype(str).values.tolist()}
(O/'01_CAPITAL_RECONSTRUCTION/CAPITAL_SUMMARY.json').write_text(json.dumps(resume, indent=1, ensure_ascii=False))
print(resume)

# Paliers de lot et relation au solde SUIVEUR (niveau C uniquement)
T['date'] = T.open_time.dt.date
paliers = T.groupby(['date'])['size'].agg(['min', 'max', 'count']).reset_index()
avant = []
s = 0.0; flux = sorted([(t, m) for t, m in zip(B.time, B.montant)] + [(t, p) for t, p in zip(T.close_time, T.profit)])
for _, r in T.sort_values('open_time').iterrows():
    while flux and flux[0][0] <= r.open_time: s += flux.pop(0)[1]
    avant.append(s)
T['solde_suiveur_avant_ouverture'] = avant
T['lot_par_1000usc_solde'] = T['size'] / T.solde_suiveur_avant_ouverture * 1000
T[['open_time', 'T_code', 'type', 'size', 'solde_suiveur_avant_ouverture', 'lot_par_1000usc_solde', 'profit']].to_csv(
    O/'02_COPY_TRADING_MODEL/volume_reconstruction.csv', index=False)
print(T.groupby(T['size'])[['solde_suiveur_avant_ouverture']].agg(['min', 'max', 'count']).round(0))
print('lot/1000 USC: mediane', round(T.lot_par_1000usc_solde.median(), 4),
      'avant 1er nov:', round(T[T.open_time < '2026-11-01'].lot_par_1000usc_solde.median(), 4),
      'apres:', round(T[T.open_time >= '2026-11-01'].lot_par_1000usc_solde.median(), 4))

# Metriques normalisees par flux (invariantes au ratio de copie)
def m(g):
    gg, pp = g[g.pnl_par_lot_usc > 0].pnl_par_lot_usc.sum(), g[g.pnl_par_lot_usc < 0].pnl_par_lot_usc.sum()
    return {'positions': len(g), 'pnl_suiveur_usc': round(g.profit.sum(), 2),
            'esperance_par_lot_usc': round(g.pnl_par_lot_usc.mean(), 2),
            'pf_par_lot': round(gg / -pp, 3) if pp < 0 else None,
            'esperance_bp_par_position': round(g.pnl_bp_position.mean(), 2),
            'taux_gagnant_pct': round((g.profit > 0).mean() * 100, 1), 'duree_med_min': round(g.duree_min.median(), 1),
            'lot_moyen_suiveur': round(g['size'].mean(), 3)}
norm = {f'T{int(k)}': m(g) for k, g in T.groupby('T_code')}
norm['TOUT'] = m(T)
(O/'03_SOURCE_VS_FOLLOWER/NORMALIZED.json').write_text(json.dumps(norm, indent=1, ensure_ascii=False))
T[['ticket', 'o_id', 'T_code', 'type', 'size', 'open_price', 'close_price', 'pnl_bp_position',
   'pnl_par_lot_usc', 'profit', 'duree_min']].to_csv(O/'03_SOURCE_VS_FOLLOWER/normalized_trade_metrics.csv', index=False)
print(json.dumps(norm, indent=1, ensure_ascii=False))
