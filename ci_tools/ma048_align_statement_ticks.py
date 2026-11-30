#!/usr/bin/env python3
"""MA-048 etape B: alignement statement <-> ticks HFM (executable:
BUY open=Ask, BUY close=Bid, SELL open=Bid, SELL close=Ask).
Offsets objectifs -3h..+3h testes sur le taux de prix dans la fenetre
+-2 s a 0,05 USD; aucun choix d'offset sur le P/L."""
import json, os, pathlib
import numpy as np, pandas as pd

O = pathlib.Path('docs/checkpoints/MA_048'); O.mkdir(parents=True, exist_ok=True)
DS = pathlib.Path('/tmp/ma048ds')
FICHIERS = {p.stem.replace('hfm_ticks_', ''): p for p in DS.glob('hfm_ticks_*.parquet')}
_cache = {}
def jour(ts):
    cle = str(ts.date())
    if cle not in _cache:
        _cache.clear()
        _cache[cle] = pd.read_parquet(FICHIERS[cle]) if cle in FICHIERS else None
        if _cache[cle] is not None: _cache[cle]['ts'] = pd.to_datetime(_cache[cle].ts)
    return _cache[cle]

def plus_proche(ts, cote):
    d = jour(ts)
    if d is None: return None
    i = d.ts.searchsorted(ts)
    candidats = [j for j in (i - 1, i) if 0 <= j < len(d)]
    if not candidats: return None
    j = min(candidats, key=lambda k: abs((d.ts.iloc[k] - ts).total_seconds()))
    r = d.iloc[j]
    return r.ts, float(r.bid if cote == 'bid' else r.ask)

def main():
    assert FICHIERS, 'aucun parquet journalier dans le dataset telecharge'
    T = pd.read_csv('docs/checkpoints/MA_040/02_HFM_RECONSTRUCTION/trade_ledger.csv', parse_dates=['open_time', 'close_time'])
    evts = []
    for _, r in T.iterrows():
        evts.append((r.open_time, 'ask' if r.type == 'buy' else 'bid', r.open_price, r.ticket if 'ticket' in r else None, 'open', r.type))
        evts.append((r.close_time, 'bid' if r.type == 'buy' else 'ask', r.close_price, r.ticket if 'ticket' in r else None, 'close', r.type))
    # offsets: taux de correspondance a +-2s et 0,05 USD
    taux = {}
    for off in range(-3, 4):
        ok = tot = 0
        for ts, cote, px, *_ in evts:
            res = plus_proche(ts + pd.Timedelta(hours=off), cote)
            if res and abs((res[0] - (ts + pd.Timedelta(hours=off))).total_seconds()) <= 2:
                tot += 1; ok += abs(res[1] - px) <= 0.05
        taux[f'{off:+d}h'] = round(ok / max(tot, 1) * 100, 1)
    meilleur = max(taux, key=taux.get); off = int(meilleur[:-1])
    lignes = []
    for ts, cote, px, ticket, kind, side in evts:
        res = plus_proche(ts + pd.Timedelta(hours=off), cote)
        if res:
            lignes.append({'ticket': ticket, 'kind': kind, 'side': side, 'statement_time': ts, 'statement_price': px,
                           'nearest_tick_time': res[0], 'time_delta_ms': (res[0] - (ts + pd.Timedelta(hours=off))).total_seconds() * 1000,
                           'executable_price': res[1], 'price_delta': res[1] - px})
    A = pd.DataFrame(lignes); A.to_csv(O / 'hfm_statement_tick_alignment.csv', index=False)
    md = A.time_delta_ms.abs(); pd_ = A.price_delta.abs()
    (O / 'ALIGNMENT_TICK.json').write_text(json.dumps({'taux_par_offset_pct': taux, 'meilleur_offset': meilleur,
        'delta_temps_ms_median': float(md.median()), 'delta_prix_median': float(pd_.median()),
        'part_prix_dans_0_05': float((pd_ <= 0.05).mean() * 100), 'evenements': len(A)}, indent=1))
    print(taux, meilleur); print(A[['time_delta_ms', 'price_delta']].abs().median().to_dict())

if __name__ == '__main__': main()
