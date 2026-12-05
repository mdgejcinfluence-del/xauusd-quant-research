#!/usr/bin/env python3
"""PANEL-C1 etape QUALITE (aucun signal calcule): pour un instrument et une
annee, sonde 2 jours temoins par mois sur datafeed Dukascopy
(BID_candles_min_1.bi5). Present = fichier decompresse avec records > 0.
Apres 6 echecs: 'non_confirme' (jamais 'absent': 503 et 404 sont indiscernables)."""
import json, lzma, pathlib, sys, time, urllib.request

CODES = {'GBPUSD': 'GBPUSD', 'AUDUSD': 'AUDUSD', 'USDCAD': 'USDCAD', 'USDCHF': 'USDCHF',
         'NZDUSD': 'NZDUSD', 'JPN225': 'JPNIDXJPY', 'UK100': 'GBRIDXGBP', 'FRA40': 'FRAIDXEUR',
         'AUS200': 'AUSIDXAUD', 'XAGUSD': 'XAGUSD'}
NOM, ANNEE = sys.argv[1], int(sys.argv[2]); CODE = CODES[NOM]
SORTIE = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/EDGE_FINDER/quality'); SORTIE.mkdir(parents=True, exist_ok=True)

def sonde(jour):
    u = f'https://datafeed.dukascopy.com/datafeed/{CODE}/{jour.year}/{jour.month-1:02d}/{jour.day:02d}/BID_candles_min_1.bi5'
    for essai in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=60) as r:
                brut = r.read()
            dec = lzma.decompress(brut)
            return {'statut': 'present', 'records': len(dec) // 24}
        except Exception as e:
            dernier = type(e).__name__; time.sleep(3 * (essai + 1))
    return {'statut': 'non_confirme', 'erreur': dernier}

import datetime as dt
mois = {}
for m in range(1, 13):
    # jours temoins: le 7 et le 21 du mois (jours ouvres probables)
    tests = [sonde(dt.date(ANNEE, m, j)) for j in (7, 21)]
    present = any(t['statut'] == 'present' and t['records'] > 100 for t in tests)
    mois[f'{ANNEE}-{m:02d}'] = {'present': present, 'tests': tests}
res = {'instrument': NOM, 'code_dukascopy': CODE, 'annee': ANNEE, 'mois': mois,
       'mois_presents': sum(1 for v in mois.values() if v['present'])}
(SORTIE / f'INV_{NOM}_{ANNEE}.json').write_text(json.dumps(res, indent=1))
print(NOM, ANNEE, 'mois presents:', res['mois_presents'], '/12', flush=True)
