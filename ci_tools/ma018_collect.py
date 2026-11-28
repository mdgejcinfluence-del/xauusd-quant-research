#!/usr/bin/env python3
"""MA-018 (CI): collecte Dukascopy publique des ticks XAUUSD couvrant les
episodes du 6-8 octobre 2026 (heure serveur UTC+2 -> UTC 5 oct 20h au
8 oct 22h), meme mecanisme que MA-EDGE-02. Aucune donnee fabriquee:
les heures vides sont tracees dans le manifeste."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure, qualite

OUT = pathlib.Path('research/MA-EDGE-02/data')

def main():
    heures = pd.date_range('2026-10-05 20:00', '2026-10-08 22:00', freq='h')
    man, par_jour = {}, {}
    for h in heures:
        df = telecharger_heure(h)
        if df is None or len(df) == 0:
            man[str(h)] = {'ticks': 0, 'statut': 'VIDE_OU_INDISPONIBLE'}
            continue
        man[str(h)] = {'ticks': int(len(df)), 'statut': 'OK', **{k: v for k, v in qualite(df).items() if k in ('bid_lt_ask_violations', 'ts_croissants')}}
        par_jour.setdefault(str(h.date()), []).append(df)
    for jour, morceaux in par_jour.items():
        p = OUT / f'duka_{jour}.parquet'
        neuf = pd.concat(morceaux)
        if p.exists(): neuf = pd.concat([pd.read_parquet(p), neuf])
        neuf = neuf.drop_duplicates('ts').sort_values('ts')
        neuf.to_parquet(p, index=False)
        print(jour, len(neuf), 'ticks')
    dest = pathlib.Path('docs/checkpoints/TRADER_003_018'); dest.mkdir(parents=True, exist_ok=True)
    (dest / 'COLLECT_MANIFEST_MA018.json').write_text(json.dumps(man, indent=1))
    print('heures OK:', sum(1 for v in man.values() if v['statut'] == 'OK'), '/', len(man))

if __name__ == '__main__':
    main()
