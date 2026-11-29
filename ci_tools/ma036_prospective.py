#!/usr/bin/env python3
"""MA-036 (gele seq608): comparaison REF-C / V04 / V12 a parametres
figes sur les 11 journees Dukascopy octobre-novembre 2026 du depot
(fenetre jamais utilisee pour selectionner ces variantes). Aucune
optimisation. Censure des trous >10min conservee par le moteur."""
import hashlib, json, pathlib, sys
import pandas as pd

sys.path.insert(0, 'ci_tools')
from ma034_combined import simuler, metriques

CONFIGS = (('REF-C', dict(cap=5, stop_fixe=-60.0)),
           ('V04', dict(cap=8, stop_fixe=-60.0)),
           ('V12', dict(cap=8, stop_fixe=-40.0)))

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def main():
    fichiers = sorted(pathlib.Path('research/MA-EDGE-02/data').glob('duka_2026-*.parquet'))
    assert fichiers, 'aucune fenetre disponible'
    frames, controle = [], []
    for f in fichiers:
        d = pd.read_parquet(f).rename(columns={'ts': 'timestamp_utc'})
        controle.append({'fichier': f.name, 'sha256': sha256(f)[:16], 'ticks': int(len(d)),
                         'debut': str(d.timestamp_utc.min()), 'fin': str(d.timestamp_utc.max())})
        frames.append(d[['timestamp_utc', 'bid', 'ask']])
    out = pathlib.Path('docs/checkpoints/MA_036'); out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(controle).to_csv(out / 'DATA_CONTROL.csv', index=False)
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    res = {}
    for nom, cfg in CONFIGS:
        p = simuler(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, **cfg)
        m = metriques(p, '2026-10-01', '2026-12-01')
        m['par_jour'] = {}
        P = pd.DataFrame(p, columns=['debut', 'signe', 'n_positions', 'pnl_bp', 'dd_bp', 'ouvert', 'stop'])
        P['jour'] = P.debut.str[:10]
        for j, g in P.groupby('jour'):
            m['par_jour'][j] = {'paniers': int(len(g)), 'pnl_bp': round(float(g.pnl_bp.sum()), 1), 'dd_bp': round(float(g.dd_bp.min()), 1)}
        res[nom] = m
        P.to_csv(out / f'PANIERS_EVAL_{nom}.csv', index=False)
        print(nom, json.dumps({k: v for k, v in m.items() if k != 'par_jour'}), flush=True)
    (out / 'EVAL_SUMMARY.json').write_text(json.dumps(res, indent=1))

if __name__ == '__main__':
    main()
