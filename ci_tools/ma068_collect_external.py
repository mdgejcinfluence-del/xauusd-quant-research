#!/usr/bin/env python3
"""MA-068 Phase 1: collecte sequentielle Dukascopy XAUUSD 2026
(janv.-sept.), ticks horaires .bi5 -> grille 1 s journaliere ->
parquets mensuels. Aucune interpolation; trous documentes."""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure
O = pathlib.Path('docs/checkpoints/MA_068'); O.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path('/tmp/ma068'); TMP.mkdir(exist_ok=True)
def main():
    inventaire, mois = [], {}
    for jour in pd.date_range('2026-01-01', '2026-09-30', freq='D'):
        morceaux, heures_ok, nticks = [], 0, 0
        for hh in range(24):
            df = telecharger_heure(jour + pd.Timedelta(hours=hh))
            if df is not None and len(df): morceaux.append(df); heures_ok += 1; nticks += len(df)
        if not morceaux:
            inventaire.append({'jour': str(jour.date()), 'ticks': 0, 'heures_ok': 0, 'premier': '', 'dernier': '', 'trous_sup300s': 0}); continue
        D = pd.concat(morceaux).sort_values('ts')
        g = D.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
        ecarts = D.ts.diff().dt.total_seconds()
        inventaire.append({'jour': str(jour.date()), 'ticks': int(nticks), 'heures_ok': heures_ok,
                           'premier': str(D.ts.iloc[0]), 'dernier': str(D.ts.iloc[-1]), 'trous_sup300s': int((ecarts > 300).sum())})
        cle = jour.strftime('2026-%m'); mois.setdefault(cle, []).append(g)
        print(jour.date(), 'ticks:', nticks, 'grille1s:', len(g), flush=True)
    for cle, morceaux in mois.items():
        G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
        G.to_parquet(TMP / f'ext_grid_{cle}.parquet'); print('mois', cle, len(G), flush=True)
    I = pd.DataFrame(inventaire); I.to_csv(O / 'data_inventory_external.csv', index=False)
    print('total ticks:', int(I.ticks.sum()), '| jours avec donnees:', int((I.ticks > 0).sum()))
if __name__ == '__main__': main()
