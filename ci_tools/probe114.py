#!/usr/bin/env python3
"""Probe disponibilite: 1 jour (15 juin, sinon 16) par annee et
instrument. Ecrit probe114.json."""
import json, lzma, pathlib, urllib.request
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE'); res = {}
for instr in ('USATECHIDXUSD', 'USA500IDXUSD', 'DEUIDXEUR'):
    res[instr] = {}
    for a in range(2012, 2027):
        ok = None
        for j in (15, 16, 14):
            u = f'https://datafeed.dukascopy.com/datafeed/{instr}/{a}/05/{j:02d}/BID_candles_min_1.bi5'
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 META-ALPHA-research'}), timeout=30) as r: brut = r.read()
                dec = lzma.decompress(brut); ok = len(dec) // 24; break
            except Exception as e:
                ok = f'ERR {type(e).__name__}'
        res[instr][str(a)] = ok
        print(instr, a, ok, flush=True)
(O / 'probe114.json').write_text(json.dumps(res, indent=1))
print('PROBE TERMINE')
