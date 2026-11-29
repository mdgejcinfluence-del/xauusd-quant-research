#!/usr/bin/env python3
"""MA-035: dispositif de validation prospective REF-C contre V12.
Parametres figes (seq606): REF-C plafond 5 / stop -60bp; V12 plafond 8
/ stop -40bp; entree, pas 7,8bp et cible +3,7bp identiques.
A executer UNIQUEMENT sur des partitions certifiees posterieures a
septembre 2026, jamais sur les fenetres deja utilisees. Verifie les
SHA-256 contre le manifeste avant toute lecture, refuse toute
partition anterieure au 2026-10-01."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd

sys.path.insert(0, 'ci_tools')
from ma034_combined import simuler, metriques

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()

def executer(fichiers, sortie):
    man = {f['file']: f for f in json.loads(pathlib.Path('docs/checkpoints/MA_021/SOURCE_SHA256_66_PARTITIONS.json').read_text())['files']}
    frames = []
    for nom in fichiers:
        p = pathlib.Path(nom)
        assert p.name in man and sha256(p) == man[p.name]['sha256_source'], f'SHA non conforme: {nom}'
        d = pd.read_parquet(p)
        assert d.timestamp_utc.min() >= pd.Timestamp('2026-10-01', tz='UTC'), 'partition anterieure a octobre 2026 refusee'
        frames.append(d[['timestamp_utc', 'bid', 'ask']])
    df = pd.concat(frames).sort_values('timestamp_utc')
    df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc).dt.tz_localize(None)
    bars = pd.DataFrame({'bid': df.set_index('timestamp_utc').bid.resample('1min').last(),
                         'ask': df.set_index('timestamp_utc').ask.resample('1min').last()}).dropna()
    out = pathlib.Path(sortie); out.mkdir(parents=True, exist_ok=True)
    res = {}
    for nom, cfg in (('REF-C', dict(cap=5, stop_fixe=-60.0)), ('V12', dict(cap=8, stop_fixe=-40.0))):
        p = simuler(bars.bid.to_numpy(), bars.ask.to_numpy(), bars.index, **cfg)
        res[nom] = metriques(p, '2026-01-01', '2027-01-01')
        pd.DataFrame(p, columns=['debut', 'signe', 'n_positions', 'pnl_bp', 'dd_bp', 'ouvert', 'stop']).to_csv(out / f'PANIERS_PROSPECTIF_{nom}.csv', index=False)
    (out / 'PROSPECTIVE_SUMMARY.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('usage: ma035_prospective.py <sortie> <partition1> [partition2 ...] — aucune donnee fournie: dispositif en attente, aucune validation fabriquee.')
        sys.exit(0)
    executer(sys.argv[2:], sys.argv[1])
