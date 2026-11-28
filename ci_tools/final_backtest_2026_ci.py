#!/usr/bin/env python3
"""FINAL BACKTEST 2026 (CI, gele seq572): TRADER_003 RECONSTRUCTED
CANDIDATE V1 sur ticks Dukascopy publics 2026-01-05 -> 2026-02-27.
Barres M1 Bid/Ask; decisions aux clotures; paniers ouverts = latents."""
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure

OUT = pathlib.Path('docs/checkpoints/TRADER_003_BACKTEST_2026'); OUT.mkdir(parents=True, exist_ok=True)
STEP, TARGET, MAXPOS = 7.8, 3.7, 14

def collect():
    heures = list(pd.date_range('2026-01-05 00:00', '2026-01-23 23:00', freq='h'))
    resultats = [telecharger_heure(h) for h in heures]  # sequentiel: le flux public limite les acces paralleles
    man, frames = {}, []
    for h, df in zip(heures, resultats):
        if df is None or len(df) == 0:
            man[str(h)] = 0; continue
        man[str(h)] = int(len(df)); frames.append(df)
    (OUT / 'COLLECT_MANIFEST_2026.json').write_text(json.dumps({'heures_ok': int(sum(1 for v in man.values() if v)), 'heures_total': len(man), 'ticks': int(sum(man.values()))}, indent=1))
    df = pd.concat(frames).drop_duplicates('ts').sort_values('ts')
    df['ts'] = pd.to_datetime(df.ts).dt.tz_localize(None)
    df = df.set_index('ts')
    bars = pd.DataFrame({'bid': df.bid.resample('1min').last(), 'ask': df.ask.resample('1min').last()}).dropna()
    bars.to_parquet(OUT / 'bars_1min_2026_jan_feb.parquet')
    return bars

def simulate(b, scenario):
    mid = (b.bid + b.ask) / 2
    ret30 = (mid / mid.shift(30) - 1) * 10000
    ret3 = (mid / mid.shift(3) - 1) * 10000
    paniers, cur = [], None
    for i in range(31, len(b)):
        t = b.index[i]
        if (t - b.index[i-1]).total_seconds() > 600:  # trou de donnees: censure, jamais de continuite fictive
            if cur is not None:
                s0 = cur['signe']; w0 = sum(p0 for p0, _ in cur['pos']) / len(cur['pos'])
                m0 = float(mid.iloc[i-1]); cur.update({'fin': None, 'pnl_bp': float(s0 * (m0 / w0 - 1) * 10000), 'ouvert': 1, 'stop': False})
                paniers.append(cur); cur = None
            continue
        prix_bid, prix_ask = float(b.bid.iloc[i]), float(b.ask.iloc[i])
        m = (prix_bid + prix_ask) / 2
        if cur is not None:
            s = cur['signe']
            wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
            flottant = s * (m / wavg - 1) * 10000
            cur['dd'] = min(cur['dd'], flottant)
            sortie = prix_bid if s > 0 else prix_ask
            gain = s * (sortie / wavg - 1) * 10000
            stop = scenario == 'C' and flottant <= -60
            if gain >= TARGET or stop:
                cur.update({'fin': str(t), 'pnl_bp': float(gain), 'ouvert': 0, 'stop': bool(stop)})
                paniers.append(cur); cur = None; continue
            maxpos = 5 if scenario == 'C' else MAXPOS
            if scenario != 'B' and len(cur['pos']) < maxpos:
                dernier = cur['pos'][-1][0]
                if -s * (m / dernier - 1) * 10000 >= STEP:
                    cur['pos'].append((prix_ask if s > 0 else prix_bid, t))
            continue
        if not (2 <= t.hour < 17):  # fenetre serveur 04h-19h a UTC+2 (janv-fev)
            continue
        r30, r3 = ret30.iloc[i], ret3.iloc[i]
        if pd.isna(r30) or pd.isna(r3): continue
        s = 0
        if r30 <= -15 and (scenario == 'D' or r3 >= 0): s = 1
        elif r30 >= 15 and (scenario == 'D' or r3 <= 0): s = -1
        if s:
            cur = {'debut': str(t), 'signe': s, 'pos': [(prix_ask if s > 0 else prix_bid, t)], 'dd': 0.0}
    if cur is not None:
        s = cur['signe']; wavg = sum(p for p, _ in cur['pos']) / len(cur['pos'])
        m = float(mid.iloc[-1])
        cur.update({'fin': None, 'pnl_bp': float(s * (m / wavg - 1) * 10000), 'ouvert': 1, 'stop': False})
        paniers.append(cur)
    return paniers

def resume(nom, paniers):
    if not paniers: return {'scenario': nom, 'paniers': 0}
    f = [p for p in paniers if not p['ouvert']]; o = [p for p in paniers if p['ouvert']]
    pnl = np.array([p['pnl_bp'] for p in paniers])
    return {'scenario': nom, 'paniers': len(paniers), 'fermes': len(f), 'ouverts': len(o),
            'taux_cloture': len(f) / len(paniers), 'pnl_total_bp': float(pnl.sum()),
            'pnl_median_fermes_bp': float(np.median([p['pnl_bp'] for p in f])) if f else None,
            'part_fermes_positifs': float(np.mean([p['pnl_bp'] > 0 for p in f])) if f else None,
            'dd_flottant_min_bp': float(min(p['dd'] for p in paniers)),
            'latent_ouverts_bp': [round(p['pnl_bp'], 1) for p in o],
            'positions_max': int(max(len(p['pos']) for p in paniers)),
            'duree_moyenne_min': float(np.mean([(pd.Timestamp(p['fin']) - pd.Timestamp(p['debut'])).total_seconds() / 60 for p in f])) if f else None,
            'stops_C': int(sum(p.get('stop', False) for p in paniers))}

def main():
    bars = collect()
    print('barres M1:', len(bars), bars.index.min(), bars.index.max())
    resultats = []
    for sc in ('A', 'B', 'C', 'D'):
        p = simulate(bars, sc)
        r = resume(sc, p); resultats.append(r)
        pd.DataFrame([{**{k: v for k, v in x.items() if k != 'pos'}, 'n_positions': len(x['pos'])} for x in p]).to_csv(OUT / f'PANIERS_{sc}.csv', index=False)
        print(json.dumps(r, ensure_ascii=False))
    (OUT / 'BACKTEST_SUMMARY.json').write_text(json.dumps(resultats, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
