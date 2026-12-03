#!/usr/bin/env python3
import pathlib, sys, urllib.request, urllib.error
import pandas as pd
sys.path.insert(0, 'ci_tools')
O = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE'); lignes = []
def log(*a):
    lignes.append(' '.join(str(x) for x in a)); print(*a, flush=True)
from edge02_dukascopy import telecharger_heure
for h in (pd.Timestamp('2026-08-17 10:00'), pd.Timestamp('2021-06-15 10:00')):
    d = telecharger_heure(h)
    log('connecteur origine XAUUSD', h, None if d is None else len(d))
u = 'https://datafeed.dukascopy.com/datafeed/EURUSD/2021/05/15/10h_ticks.bi5'
for ua in ('Mozilla/5.0 META-ALPHA-research', 'Mozilla/5.0 research', 'Mozilla/5.0'):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': ua}), timeout=30) as r: log('EURUSD direct', ua, r.status, len(r.read()))
    except urllib.error.HTTPError as e: log('EURUSD direct', ua, 'HTTP', e.code)
    except Exception as e: log('EURUSD direct', ua, type(e).__name__)
(O / 'PROBE2_LOG.txt').write_text('\n'.join(lignes))
