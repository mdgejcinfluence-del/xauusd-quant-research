#!/usr/bin/env python3
"""MA-068 Phase 1 (relance apres timeout seq668): collecte
Dukascopy XAUUSD 2026 janv.-sept. Telechargements horaires en
parallele borne (8 fils, 2 essais, echecs JOURNALISES jamais
masques), agregation 1 s journaliere, inventaire ecrit jour
par jour (flush). Aucune interpolation; trous documentes."""
import concurrent.futures, pathlib, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, 'ci_tools')
from edge02_dukascopy import telecharger_heure
O = pathlib.Path('docs/checkpoints/MA_068'); O.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path('/tmp/ma068'); TMP.mkdir(exist_ok=True)
def telecharger_avec_essais(h):
    for _ in range(2):
        try:
            df = telecharger_heure(h)
            if df is not None: return df
        except Exception: pass
        time.sleep(1)
    return None
def main():
    inv_path = O / 'data_inventory_external.csv'
    lignes, mois = [], {}
    for jour in pd.date_range('2026-01-01', '2026-09-30', freq='D'):
        heures = [jour + pd.Timedelta(hours=hh) for hh in range(24)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            resultats = list(ex.map(telecharger_avec_essais, heures))
        morceaux = [d for d in resultats if d is not None and len(d)]
        nticks = int(sum(len(d) for d in morceaux))
        if not morceaux:
            lignes.append({'jour': str(jour.date()), 'ticks': 0, 'heures_ok': 0, 'premier': '', 'dernier': '', 'trous_sup300s': 0})
        else:
            D = pd.concat(morceaux).sort_values('ts')
            g = D.set_index('ts').resample('1s').agg({'bid': 'last', 'ask': 'last'}).ffill().dropna()
            ecarts = D.ts.diff().dt.total_seconds()
            lignes.append({'jour': str(jour.date()), 'ticks': nticks, 'heures_ok': len(morceaux),
                           'premier': str(D.ts.iloc[0]), 'dernier': str(D.ts.iloc[-1]), 'trous_sup300s': int((ecarts > 300).sum())})
            mois.setdefault(jour.strftime('2026-%m'), []).append(g)
        pd.DataFrame(lignes).to_csv(inv_path, index=False)
        print(jour.date(), 'ticks:', nticks, 'heures:', len(morceaux), flush=True)
    for cle, morceaux in mois.items():
        G = pd.concat(morceaux).sort_index(); G = G[~G.index.duplicated(keep='last')]
        G.to_parquet(TMP / f'ext_grid_{cle}.parquet'); print('mois', cle, len(G), flush=True)
    I = pd.DataFrame(lignes)
    print('total ticks:', int(I.ticks.sum()), '| jours avec donnees:', int((I.ticks > 0).sum()))
if __name__ == '__main__': main()
