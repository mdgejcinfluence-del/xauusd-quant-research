#!/usr/bin/env python3
"""Analyse factuelle du rapport copieur joint (rapport.htm):
extraction, paniers, seeds, sorties, edge. Aucune hypothese
d'indicateur: uniquement tickets/timestamps/sens/lots/prix/P&L."""
import re, pathlib
import numpy as np, pandas as pd
SRC = '/tmp/arena-coding-uploads/rapport.htm'
O = pathlib.Path('docs/checkpoints/RAPPORT_COPIEUR_2026'); O.mkdir(parents=True, exist_ok=True)
def main():
    s = open(SRC, encoding='utf-8', errors='ignore').read()
    sec = s[s.index('Closed Transactions'):s.index('Open Trades')]
    def cells(r): return [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
    lignes = [cells(r) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', sec, re.S)]
    trades, balances = [], []
    for d in lignes:
        if len(d) == 14 and d[2] in ('buy', 'sell'):
            trades.append({'ticket': int(d[0]), 'open': pd.Timestamp(d[1]), 'side': d[2], 'lots': float(d[3]), 'item': d[4],
                           'open_price': float(d[5]), 'sl': float(d[6]), 'tp': float(d[7]), 'close': pd.Timestamp(d[8]),
                           'close_price': float(d[9]), 'commission': float(d[10]), 'taxes': float(d[11]), 'swap': float(d[12]), 'profit': float(d[13])})
        elif len(d) == 5 and d[2] == 'balance':
            balances.append({'ticket': int(d[0]), 'time': pd.Timestamp(d[1]), 'ref': d[3], 'montant': float(d[4].replace(' ', ''))})
    T = pd.DataFrame(trades).sort_values('open').reset_index(drop=True)
    B = pd.DataFrame(balances)
    T.to_csv(O / 'trades_extraits.csv', index=False); B.to_csv(O / 'operations_balance.csv', index=False)
    print('trades fermes:', len(T), '| periode:', T.open.min(), '->', T.close.max(), '| symbole:', T.item.unique())
    print('BUY:', int((T.side == 'buy').sum()), 'SELL:', int((T.side == 'sell').sum()), '| PnL net total:', round(T.profit.sum(), 2),
          '| commissions:', T.commission.sum(), '| swaps:', T.swap.sum(), '| SL non nuls:', int((T.sl != 0).sum()), '| TP non nuls:', int((T.tp != 0).sum()))
    print('balances:', len(B), '| depots:', round(B[B.montant > 0].montant.sum(), 2), '| retraits/frais:', round(B[B.montant < 0].montant.sum(), 2))
    # --- paniers: meme sens, chaines chevauchantes (ouverture avant la cloture max du panier en cours)
    T['basket_id'] = -1; paniers = []
    en_cours = {}
    bid = 0
    for i, r in T.iterrows():
        cote = r.side
        if cote in en_cours and r.open <= en_cours[cote]['close_max']:
            en_cours[cote]['idx'].append(i); en_cours[cote]['close_max'] = max(en_cours[cote]['close_max'], r.close)
        else:
            if cote in en_cours: paniers.append(en_cours[cote])
            en_cours[cote] = {'side': cote, 'idx': [i], 'close_max': r.close, 'id': bid}; bid += 1
        T.loc[i, 'basket_id'] = en_cours[cote]['id']
    paniers += list(en_cours.values())
    lignes_p = []
    for p in paniers:
        g = T.loc[p['idx']].sort_values('open')
        seed = g.iloc[0]
        lignes_p.append({'basket_id': p['id'], 'side': p['side'], 'n_positions': len(g), 'seed_time': seed.open,
                         'open_last': g.open.max(), 'close_last': g.close.max(), 'duree_min': (g.close.max() - seed.open).total_seconds() / 60,
                         'lots_total': round(g.lots.sum(), 2), 'lot_seed': seed.lots, 'lots_progression': '/'.join(str(x) for x in g.lots),
                         'prix_moyen_pondere_entree': round((g.open_price * g.lots).sum() / g.lots.sum(), 2),
                         'ecarts_prix_paliers': '/'.join(str(round(abs(x), 2)) for x in g.open_price.diff().dropna()),
                         'delais_paliers_min': '/'.join(str(round(x, 1)) for x in (g.open.diff().dt.total_seconds() / 60).dropna()),
                         'ecart_cloture_s': int((g.close.max() - g.close.min()).total_seconds()) if len(g) > 1 else 0,
                         'pnl_net': round(g.profit.sum(), 2)})
    P = pd.DataFrame(lignes_p).sort_values('seed_time').reset_index(drop=True)
    P.to_csv(O / 'paniers_reconstruits.csv', index=False)
    print('paniers:', len(P), '| profondeurs:', P.n_positions.value_counts().sort_index().to_dict())
    print('paniers gagnants:', int((P.pnl_net > 0).sum()), '| perdants:', int((P.pnl_net < 0).sum()), '| PnL paniers:', round(P.pnl_net.sum(), 2))
    print(P.groupby('n_positions').agg(paniers=('pnl_net', 'size'), pnl=('pnl_net', 'sum'), pnl_moyen=('pnl_net', 'mean'), win=('pnl_net', lambda x: round((x > 0).mean() * 100, 1))).round(2).to_string())
    # --- seeds
    seeds = P.copy()
    seeds['heure'] = pd.to_datetime(seeds.seed_time).dt.hour; seeds['minute'] = pd.to_datetime(seeds.seed_time).dt.minute
    seeds['jour_semaine'] = pd.to_datetime(seeds.seed_time).dt.day_name()
    seeds['cooldown_min'] = (pd.to_datetime(seeds.seed_time).diff().dt.total_seconds() / 60).round(1)
    seeds.to_csv(O / 'seeds.csv', index=False)
    print('seeds par heure:'); print(seeds.heure.value_counts().sort_index().to_dict())
    print('minutes des seeds (top):', seeds.minute.value_counts().head(10).to_dict())
    print('jours:', seeds.jour_semaine.value_counts().to_dict())
    print('cooldown median (min):', seeds.cooldown_min.median(), '| alternance sens:', int((seeds.side != seeds.side.shift()).sum()), '/', len(seeds) - 1)
if __name__ == '__main__': main()
