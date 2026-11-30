#!/usr/bin/env python3
"""MA-040: reconstruction independante du releve HFM depuis le HTML brut.
Le CSV certifie TRADER_003 ne sert qu'a la comparaison croisee finale.
Produit ledgers, timeline de concurrence, metadonnees T/o, sequences T=4,
volume/capital, regroupements, esperances par niveau."""
import json, pathlib, re
import numpy as np, pandas as pd

SRC = pathlib.Path('/tmp/arena-coding-uploads/DetailedStatement.htm')
RAC = pathlib.Path('docs/checkpoints/MA_040')
html = SRC.read_text(errors='ignore')
rows = re.findall(r'<tr[^>]*align=right[^>]*>(.*?)</tr>', html, re.S)
trades, balances = [], []
for r in rows:
    titre = re.search(r'title="([^"]*)"', r)
    cellules = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
    titre = titre.group(1) if titre else ''
    if len(cellules) >= 14 and cellules[2] in ('buy', 'sell'):
        m = dict(re.findall(r'(\w+)=(\d+)', titre))
        trades.append({'ticket': int(cellules[0]), 'o_id': int(m.get('o', 0)), 'T_code': int(m.get('T', 0)),
                       'open_time': cellules[1], 'type': cellules[2], 'size': float(cellules[3]),
                       'item': cellules[4], 'open_price': float(cellules[5]), 'sl': cellules[6], 'tp': cellules[7],
                       'close_time': cellules[8], 'close_price': float(cellules[9]),
                       'commission': float(cellules[10].replace(' ', '')), 'taxes': float(cellules[11].replace(' ', '')),
                       'swap': float(cellules[12].replace(' ', '')), 'profit': float(cellules[13].replace(' ', ''))})
    elif len(cellules) >= 3 and cellules[2] == 'balance':
        balances.append({'ticket': int(cellules[0]), 'time': cellules[1], 'libelle_brut': cellules[3],
                         'code': titre, 'montant': float(cellules[-1].replace(' ', ''))})
T = pd.DataFrame(trades); B = pd.DataFrame(balances)
for c in ('open_time', 'close_time'): T[c] = pd.to_datetime(T[c])
B['time'] = pd.to_datetime(B.time)
T['duree_min'] = (T.close_time - T.open_time).dt.total_seconds() / 60
T['sens'] = np.where(T.type == 'buy', 1, -1)
T['pnl_verif'] = T.sens * (T.close_price - T.open_price) * T['size'] * 100
T['ecart_identite_usc'] = (T.pnl_verif - T.profit).abs()
T = T.sort_values('open_time').reset_index(drop=True)
T.to_csv(RAC/'02_HFM_RECONSTRUCTION/trade_ledger.csv', index=False)
B.sort_values('time').to_csv(RAC/'02_HFM_RECONSTRUCTION/balance_ledger.csv', index=False)

stats = {'positions': int(len(T)), 'buy': int((T.type == 'buy').sum()), 'sell': int((T.type == 'sell').sum()),
         'gagnantes': int((T.profit > 0).sum()), 'perdantes': int((T.profit < 0).sum()), 'nulles': int((T.profit == 0).sum()),
         'pnl_net_usc': float(T.profit.sum()), 'pnl_buy': float(T[T.type == 'buy'].profit.sum()),
         'pnl_sell': float(T[T.type == 'sell'].profit.sum()), 'volume_total_lots': float(T['size'].sum()),
         'profit_factor': float(T[T.profit > 0].profit.sum() / -T[T.profit < 0].profit.sum()),
         'commissions': float(T.commission.sum()), 'swaps': float(T.swap.sum()), 'taxes': float(T.taxes.sum()),
         'identite_ecart_max': float(T.ecart_identite_usc.max()),
         'balance_ecritures': B.groupby(B.code.str.split('/').str[0]).montant.agg(['count', 'sum']).round(2).to_dict(),
         'somme_balance': float(B.montant.sum()), 'identite_comptable': float(B.montant.sum() + T.profit.sum())}
# Comparaison croisee au CSV certifie (n est pas la source, juste un controle)
C = pd.read_csv('docs/checkpoints/TRADER_003/trades_certified.csv')
stats['csv_certifie_lignes'] = int(len(C)); stats['csv_certifie_pnl'] = float(C.profit.sum())
stats['tickets_identiques'] = sorted(C.ticket) == sorted(T.ticket)
(RAC/'02_HFM_RECONSTRUCTION/RECONSTRUCTION_STATS.json').write_text(json.dumps(stats, indent=1, ensure_ascii=False))
print(json.dumps(stats, indent=1, ensure_ascii=False))

# --- Timeline de concurrence (evenements ouverture/cloture, bornes: ouverture <= t < cloture)
ev = []
for _, r in T.iterrows():
    ev.append((r.open_time, 1, r)); ev.append((r.close_time, -1, r))
ev.sort(key=lambda x: (x[0], -x[1]))
timeline, ob, os_ = [], 0, 0
for t, d, r in ev:
    if d == 1:
        if r.type == 'buy': ob += 1
        else: os_ += 1
    else:
        if r.type == 'buy': ob -= 1
        else: os_ -= 1
    timeline.append({'instant': t, 'evenement': 'ouverture' if d == 1 else 'cloture', 'ticket': int(r.ticket),
                     'direction': r.type, 'T_code': int(r.T_code), 'buy_ouverts': ob, 'sell_ouverts': os_,
                     'total_ouverts': ob + os_})
TL = pd.DataFrame(timeline); TL.to_csv(RAC/'03_CONCURRENCY/position_timeline.csv', index=False)
stats_conc = {'max_simultanees': int(TL.total_ouverts.max()), 'max_buy': int(TL.buy_ouverts.max()),
              'max_sell': int(TL.sell_ouverts.max()),
              'instants_avec_buy_et_sell': int(((TL.buy_ouverts > 0) & (TL.sell_ouverts > 0)).sum()),
              'premier_instant_mixte': str(TL[(TL.buy_ouverts > 0) & (TL.sell_ouverts > 0)].instant.min())}
(RAC/'03_CONCURRENCY/CONCURRENCY_STATS.json').write_text(json.dumps(stats_conc, indent=1))
print(stats_conc)
# Fenetres de chevauchement oppose: intervalles continus ou les deux directions coexistent
TL['mixte'] = (TL.buy_ouverts > 0) & (TL.sell_ouverts > 0)
fenetres, debut, mb, ms = [], None, 0, 0
for _, r in TL.iterrows():
    if r.mixte and debut is None: debut, mb, ms = r.instant, r.buy_ouverts, r.sell_ouverts
    if r.mixte: mb, ms = max(mb, r.buy_ouverts), max(ms, r.sell_ouverts)
    if not r.mixte and debut is not None:
        fenetres.append({'debut': debut, 'fin': r.instant, 'max_buy': mb, 'max_sell': ms}); debut = None
pd.DataFrame(fenetres).to_csv(RAC/'03_CONCURRENCY/overlap_windows.csv', index=False)
print(f"fenetres mixtes: {len(fenetres)}")

# --- Metadonnees T et o
T['mois'] = T.open_time.dt.strftime('%Y-%m')
gt = T.groupby('T_code').agg(positions=('profit', 'size'), pnl=('profit', 'sum'),
    taux_gagnant=('profit', lambda s: (s > 0).mean() * 100), duree_med=('duree_min', 'median'),
    duree_moy=('duree_min', 'mean'), lots=('size', 'sum'), buy=('type', lambda s: (s == 'buy').sum()),
    volume_moyen=('size', 'mean'), debut=('open_time', 'min'), fin=('open_time', 'max')).round(3)
gt.to_csv(RAC/'04_METADATA/T_code_analysis.csv')
T.to_csv(RAC/'04_METADATA/trades_avec_T.csv', index=False)
ids = {'o_uniques': int(T.o_id.nunique()), 'o_doublons': int(len(T) - T.o_id.nunique()),
       'o_croissant_avec_open_time': bool((T.sort_values('open_time').o_id.diff().dropna() > 0).all()),
       'o_egal_ticket': bool((T.o_id == T.ticket).all()),
       'correlation_o_ticket': float(T[['o_id', 'ticket']].corr().iloc[0, 1])}
(RAC/'04_METADATA/order_id_analysis.json').write_text(json.dumps(ids, indent=1)); print(ids)
print(gt)

# --- Sequences T=4 (groupes par cloture commune)
for i, (ct, g) in enumerate(T[T.T_code == 4].groupby('close_time'), 1):
    g = g.sort_values('open_time').copy()
    g['prix_moyen_pondere_cum'] = (g.open_price * g['size']).cumsum() / g['size'].cumsum()
    g['ecart_ouverture_precedente_min'] = g.open_time.diff().dt.total_seconds() / 60
    g['pas_prix_vs_precedente_bp'] = g.sens * (g.open_price / g.open_price.shift() - 1) * 10000
    g.to_csv(RAC/f'05_T4_INVESTIGATION/sequence_{g.open_time.min():%Y_%m_%d}.csv', index=False)
    print('T4 seq', i, g.open_time.min(), 'n=', len(g), 'pnl=', g.profit.sum())

# --- Volume / capital: solde reconstitue avant chaque ouverture
flux = [(t, 0, m) for t, m in zip(B.time, B.montant)] + [(t, 1, p) for t, p in zip(T.close_time, T.profit)]
flux.sort(); solde = 0.0; solde_avant = {}
for t, k, m in flux:
    if k == 0: solde += m
    else: solde_avant[t] = solde; solde += m
T['solde_reconstitue_avant_cloture'] = [solde_avant[t] for t in T.close_time]
lots = T.groupby(T.open_time.dt.strftime('%Y-%m-%d'))['size'].agg(['min', 'max', 'nunique', 'count'])
T[['open_time', 'type', 'T_code', 'size', 'profit', 'solde_reconstitue_avant_cloture']].to_csv(
    RAC/'06_VOLUME_CAPITAL/volume_timeline.csv', index=False)
print(lots)
corr = T[['size', 'solde_reconstitue_avant_cloture']].corr().iloc[0, 1]
print('corr lot/solde reconstitue:', round(corr, 3), '| lots distincts:', sorted(T['size'].unique()))

# --- Regroupements: par direction+continuite (episode = fermetures communes ou recouvrement meme direction)
T['groupe_direction_continu'] = 0
gid = 0
for sens, g in T.groupby('sens'):
    finmax = None
    for idx, r in g.sort_values('open_time').iterrows():
        if finmax is None or r.open_time > finmax: gid += 1; finmax = r.close_time
        else: finmax = max(finmax, r.close_time)
        T.loc[idx, 'groupe_direction_continu'] = gid
T['episode_T'] = T.groupby(['T_code', 'close_time']).ngroup()
seqT = T.groupby(['T_code', 'close_time']).agg(positions=('profit', 'size'), pnl=('profit', 'sum'),
    direction=('type', 'first'), debut=('open_time', 'min'), fin=('close_time', 'max')).reset_index()
seqT.to_csv(RAC/'07_EPISODE_RECONSTRUCTION/sequence_ledger.csv', index=False)
T[['ticket', 'T_code', 'type', 'open_time', 'close_time', 'groupe_direction_continu', 'episode_T', 'profit']].to_csv(
    RAC/'07_EPISODE_RECONSTRUCTION/position_to_sequence.csv', index=False)
print('groupes direction continus:', T.groupe_direction_continu.nunique(), '| sequences T+cloture commune:', len(seqT))
print(seqT.groupby('T_code').agg(sequences=('positions', 'size'), pnl=('pnl', 'sum')).round(2))

# --- Esperances par niveau
def exp_(s): 
    g, p = s[s > 0].sum(), s[s < 0].sum()
    return {'n': int(len(s)), 'pnl': round(float(s.sum()), 2), 'esperance': round(float(s.mean()), 2),
            'pf': round(float(g / -p), 3) if p < 0 else None, 'taux_gagnant_pct': round(float((s > 0).mean() * 100), 1)}
niveaux = {'position_tout': exp_(T.profit),
           **{f'position_T{k}': exp_(g.profit) for k, g in T.groupby('T_code')},
           **{f'position_{k}': exp_(g.profit) for k, g in T.groupby('type')},
           **{f'sequence_T{k}': exp_(g.pnl) for k, g in seqT.groupby('T_code')},
           'portefeuille_par_jour': exp_(T.groupby(T.close_time.dt.date).profit.sum())}
(RAC/'09_FINANCIAL_ENGINE/EXPECTANCY.json').write_text(json.dumps(niveaux, indent=1, ensure_ascii=False))
print(json.dumps(niveaux, indent=1, ensure_ascii=False))
