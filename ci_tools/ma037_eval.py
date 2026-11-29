#!/usr/bin/env python3
"""MA-037 (gele seq610): detection des episodes de derive (definition
preenregistree) puis comparaison REF-C/V04/V12 sur toutes les
journees Dukascopy disponibles, episodes analyses separement."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd

sys.path.insert(0, 'ci_tools')
from ma034_combined import simuler, metriques
CONFIGS = (('REF-C', dict(cap=5, stop_fixe=-60.0)), ('V04', dict(cap=8, stop_fixe=-60.0)), ('V12', dict(cap=8, stop_fixe=-40.0)))
OUT = pathlib.Path('docs/checkpoints/MA_037'); OUT.mkdir(parents=True, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def main():
    fichiers = sorted(pathlib.Path('research/MA-EDGE-02/data').glob('duka_2026-*.parquet'))
    frames, controle = [], []
    for f in fichiers:
        d = pd.read_parquet(f).rename(columns={'ts': 'timestamp_utc'})
        controle.append({'fichier': f.name, 'sha256': sha256(f)[:16], 'ticks': int(len(d)), 'debut': str(d.timestamp_utc.min()), 'fin': str(d.timestamp_utc.max())})
        frames.append(d[['timestamp_utc', 'bid', 'ask']])
    pd.DataFrame(controle).to_csv(OUT / 'DATA_CONTROL_MA037.csv', index=False)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    mid = (bars.bid + bars.ask) / 2
    # detection d episodes: fenetre 8h (480 barres), deplacement >=250bp, retracement <=90bp
    move = (mid / mid.shift(480) - 1) * 10000
    episodes = []
    marques = np.zeros(len(bars), dtype=bool)
    for i in range(480, len(bars)):
        m = move.iloc[i]
        if pd.isna(m) or abs(m) < 250: continue
        fen = mid.iloc[i-480:i+1]
        if fen.isna().sum() > 48: continue
        chemin = (fen / fen.iloc[0] - 1) * 10000 * np.sign(m)
        retracement = float((chemin.cummax() - chemin).max())
        if retracement <= 90:
            marques[i-480:i+1] = True
            if not episodes or (fen.index[0] - episodes[-1][1]).total_seconds() > 3600:
                episodes.append([fen.index[0], fen.index[-1], round(float(m), 1)])
            else:
                episodes[-1][1] = fen.index[-1]
    pd.DataFrame(episodes, columns=['debut', 'fin', 'deplacement_bp']).to_csv(OUT / 'DRIFT_EPISODES.csv', index=False)
    bars['episode'] = marques
    res = {'episodes_detectes': len(episodes), 'episodes': [[str(a), str(b), c] for a, b, c in episodes], 'moteurs': {}}
    for nom, cfg in CONFIGS:
        p = simuler(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, **cfg)
        P = pd.DataFrame(p, columns=['debut', 'signe', 'n_positions', 'pnl_bp', 'dd_bp', 'ouvert', 'stop'])
        P['en_episode'] = pd.to_datetime(P.debut).isin(bars.index[bars.episode])
        m = metriques(p, '2026-10-01', '2026-12-01')
        ep = P[P.en_episode]
        m['paniers_en_episode'] = int(len(ep)); m['pnl_en_episode'] = round(float(ep.pnl_bp.sum()), 1) if len(ep) else 0.0
        res['moteurs'][nom] = m
        P.to_csv(OUT / f'PANIERS_MA037_{nom}.csv', index=False)
        print(nom, json.dumps(m), flush=True)
    (OUT / 'MA037_SUMMARY.json').write_text(json.dumps(res, indent=1))

if __name__ == '__main__':
    main()
